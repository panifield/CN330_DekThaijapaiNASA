"""Tests for api.horizons_positions — ไม่ต่ออินเทอร์เน็ตจริง (จำลองการตอบกลับของ API ด้วย mock)

รันด้วย: python -m unittest tests.test_horizons_positions -v
"""

import unittest
from datetime import datetime, timezone
from unittest import mock

import requests

from api import horizons_positions as hp
from api.horizons_positions import (
    BODY_IDS,
    HorizonsPositionError,
    fetch_body_positions,
    fetch_sky_positions,
    julian_day,
    parse_positions,
)

# เวลาเกิดสองคน (เที่ยงวันเวลาไทย = 05:00 UTC)
BIRTH_2006 = datetime(2006, 2, 23, 5, 0, tzinfo=timezone.utc)
BIRTH_1995 = datetime(1995, 7, 15, 5, 0, tzinfo=timezone.utc)

# ข้อความผลลัพธ์จริงจาก Horizons สำหรับดวงจันทร์ (ตัดส่วนหัวออกบางส่วน)
# Horizons ตอบกลับเรียงตามเวลาเสมอ (1995 มาก่อน 2006)
MOON_RESULT = """\
Target body name: Moon (301)                      {source: DE441}
Center body name: Earth (399)                     {source: DE441}
*******************************************************************************
 Date__(UT)__HR:MN:SC.fff, , , R.A.___(ICRF), DEC____(ICRF),
************************************************************
$$SOE
 1995-Jul-15 05:00:00.000, , , 330.788749271,  -7.226959738,
 2006-Feb-23 05:00:00.000, , , 267.758173765, -28.610950052,
$$EOE
*******************************************************************************
"""


def fake_response(payload=None, status=200, json_error=False):
    """สร้าง response ปลอมของ requests.get"""
    response = mock.Mock()
    response.status_code = status
    if status >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(f"{status}")
    if json_error:
        response.json.side_effect = ValueError("not json")
    else:
        response.json.return_value = payload
    return response


def table(*rows):
    """สร้างข้อความผลลัพธ์ Horizons จากแถว (RA, Dec)"""
    lines = "\n".join(f" 2000-Jan-01 05:00:00.000, , , {ra}, {dec}," for ra, dec in rows)
    return f"header\n$$SOE\n{lines}\n$$EOE\n"


class JulianDayTests(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(julian_day(BIRTH_2006), 2453789.708333, places=6)

    def test_requires_timezone(self):
        with self.assertRaises(ValueError):
            julian_day(datetime(2006, 2, 23, 5, 0))


class ApiSuccessTests(unittest.TestCase):
    """API ตอบกลับสำเร็จ"""

    @mock.patch("api.horizons_positions.requests.get")
    def test_returns_positions_in_same_order_as_request(self, get):
        get.return_value = fake_response({"result": MOON_RESULT})
        positions = fetch_body_positions("Moon", [BIRTH_2006, BIRTH_1995])
        # ขอ 2006 ก่อน ต้องได้ 2006 ก่อน แม้ API จะตอบ 1995 มาก่อน
        self.assertEqual(positions, [(267.758173765, -28.610950052), (330.788749271, -7.226959738)])

    @mock.patch("api.horizons_positions.requests.get")
    def test_sends_expected_parameters(self, get):
        get.return_value = fake_response({"result": MOON_RESULT})
        fetch_body_positions("Moon", [BIRTH_2006, BIRTH_1995])
        params = get.call_args.kwargs["params"]
        self.assertEqual(params["COMMAND"], "'301'")
        self.assertEqual(params["CENTER"], "'500@399'")
        self.assertEqual(params["QUANTITIES"], "'1'")
        self.assertEqual(params["TIME_TYPE"], "'UT'")
        self.assertEqual(params["TLIST"], "'2449913.708333' '2453789.708333'")  # เรียงตามเวลา
        self.assertIn("timeout", get.call_args.kwargs)

    @mock.patch("api.horizons_positions.requests.get")
    def test_same_birthday_is_sent_once(self, get):
        # Horizons ตอบ error ถ้ามีเวลาซ้ำใน TLIST จึงต้องส่งครั้งเดียว
        get.return_value = fake_response({"result": table((10.0, 20.0))})
        positions = fetch_body_positions("Mars", [BIRTH_2006, BIRTH_2006])
        self.assertEqual(get.call_args.kwargs["params"]["TLIST"], "'2453789.708333'")
        self.assertEqual(positions, [(10.0, 20.0), (10.0, 20.0)])

    @mock.patch("api.horizons_positions.requests.get")
    def test_fetch_sky_positions_returns_moon_and_all_planets(self, get):
        # ให้แต่ละดาวตอบ RA ไม่ซ้ำกัน (ใช้รหัสดาวเป็น RA) เพื่อเช็คว่าจับคู่ถูกดวง
        def answer(_url, params, timeout):
            body_id = float(params["COMMAND"].strip("'"))
            return fake_response({"result": table((body_id, 1.0), (body_id, 2.0))})

        get.side_effect = answer
        sky = fetch_sky_positions([BIRTH_1995, BIRTH_2006])
        self.assertEqual(set(sky), set(BODY_IDS))
        self.assertEqual(get.call_count, 9)
        for body, body_id in BODY_IDS.items():
            with self.subTest(body=body):
                self.assertEqual(sky[body], [(float(body_id), 1.0), (float(body_id), 2.0)])


class ApiFailureTests(unittest.TestCase):
    """API ล้มเหลวแบบต่าง ๆ → ต้อง raise HorizonsPositionError พร้อมข้อความภาษาไทยเสมอ"""

    def assert_fails(self, get_mock_kwargs, message):
        with mock.patch("api.horizons_positions.requests.get", **get_mock_kwargs):
            with self.assertRaisesRegex(HorizonsPositionError, message):
                fetch_body_positions("Moon", [BIRTH_2006])

    def test_no_internet(self):
        self.assert_fails({"side_effect": requests.ConnectionError("offline")}, "อินเทอร์เน็ต")

    def test_timeout(self):
        self.assert_fails({"side_effect": requests.Timeout("slow")}, "ช้าเกินไป")

    def test_server_error_status(self):
        self.assert_fails({"return_value": fake_response(status=503)}, "503")

    def test_response_is_not_json(self):
        self.assert_fails({"return_value": fake_response(json_error=True)}, "อ่านข้อมูล")

    def test_api_reports_error(self):
        payload = {"error": "BATVAR: unreadable TLIST value", "result": "..."}
        self.assert_fails({"return_value": fake_response(payload)}, "BATVAR")

    def test_missing_result(self):
        self.assert_fails({"return_value": fake_response({"signature": {}})}, "ไม่มีผลลัพธ์")

    def test_no_ephemeris_table(self):
        self.assert_fails({"return_value": fake_response({"result": "no table here"})}, "ไม่พบตาราง")

    def test_wrong_number_of_rows(self):
        payload = {"result": table((1.0, 2.0), (3.0, 4.0))}  # ขอ 1 เวลา แต่ได้ 2 แถว
        self.assert_fails({"return_value": fake_response(payload)}, "2 แถว")

    def test_unreadable_row(self):
        payload = {"result": "$$SOE\n 2006-Feb-23 05:00, , , n.a., n.a.,\n$$EOE"}
        self.assert_fails({"return_value": fake_response(payload)}, "อ่านตำแหน่ง")

    def test_empty_table(self):
        with self.assertRaisesRegex(HorizonsPositionError, "ว่างเปล่า"):
            parse_positions("$$SOE\n\n$$EOE")

    @mock.patch("api.horizons_positions.fetch_body_positions")
    def test_one_body_failing_fails_everything(self, fetch_one):
        def answer(body, _moments):
            if body == "Saturn":
                raise HorizonsPositionError("เชื่อมต่ออินเทอร์เน็ตไม่ได้")
            return [(0.0, 0.0)]

        fetch_one.side_effect = answer
        with self.assertRaisesRegex(HorizonsPositionError, "อินเทอร์เน็ต"):
            fetch_sky_positions([BIRTH_2006])


class ParallelLimitTests(unittest.TestCase):
    def test_uses_at_most_two_parallel_requests(self):
        self.assertLessEqual(hp.MAX_PARALLEL_REQUESTS, 2)


if __name__ == "__main__":
    unittest.main()
