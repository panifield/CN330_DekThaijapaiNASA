"""Tests for api.jpl_horizons — ไม่เรียกอินเทอร์เน็ตจริง (ใช้ mock แทน)"""

import unittest
from datetime import date
from unittest.mock import MagicMock, patch

import requests

from api.jpl_horizons import (
    HorizonsError,
    PlanetData,
    fetch_all_planets,
    fetch_planet_data,
    parse_distance_au,
    parse_orbital_period_days,
)

DAY = date(2026, 12, 9)

# ตัวอย่างข้อความจริงจาก Horizons (ตัดมาบางส่วน) — แต่ละดาวเขียนหัวข้อไม่เหมือนกัน
MERCURY_HEADER = """
  Sidereal orb. per.    =  0.2408467 y    Mean Orbit vel.  km/s = 47.362
  Sidereal orb. per.    = 87.969257  d    Escape vel. km/s      =  4.435
"""
VENUS_HEADER = """
  Sidereal orb. per., y =   0.61519726   Orbit speed, km/s     =   35.021
  Sidereal orb. per., d = 224.70079922   Escape speed, km/s    =   10.361
"""
EARTH_HEADER = """
  Obliquity to orbit, deg  = 23.4392911  Sidereal orb period  = 1.0000174 y
  Orbital speed, km/s      = 29.79       Sidereal orb period  = 365.25636 d
"""
MARS_HEADER = """
  Mean sidereal orb per =    1.88081578 y Visual mag. V(1,0)    =  -1.52
  Mean sidereal orb per =  686.98 d       Orbital speed,  km/s  =  24.13
"""
SATURN_HEADER = """
  Sidereal orbit period = 29.447498 yr    Sidereal orbit period  = 10755.698 d
"""
EPHEMERIS = """
 Date__(UT)__HR:MN             delta      deldot
***************************************************
$$SOE
 2026-Dec-09 00:00     29.6113266375529  29.0872780
 2026-Dec-10 00:00     29.6281638107425  29.2168888
$$EOE
"""


def fake_response(status=200, payload=None):
    response = MagicMock()
    response.status_code = status
    response.json.return_value = payload or {}
    if status >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(f"{status}")
    return response


class ParseOrbitalPeriodTests(unittest.TestCase):
    def test_every_header_style(self):
        cases = {
            "Mercury": (MERCURY_HEADER, 87.969257),
            "Venus": (VENUS_HEADER, 224.70079922),
            "Earth": (EARTH_HEADER, 365.25636),
            "Mars": (MARS_HEADER, 686.98),
            "Saturn": (SATURN_HEADER, 10755.698),
        }
        for planet, (text, expected) in cases.items():
            with self.subTest(planet=planet):
                self.assertAlmostEqual(parse_orbital_period_days(text), expected)

    def test_missing_period(self):
        with self.assertRaises(HorizonsError):
            parse_orbital_period_days("no physical data here")


class ParseDistanceTests(unittest.TestCase):
    def test_first_row_delta(self):
        self.assertAlmostEqual(parse_distance_au(EPHEMERIS), 29.6113266375529)

    def test_skips_flag_columns(self):
        text = "$$SOE\n 2026-Dec-09 00:00 *m   1.3349  20.15\n$$EOE"
        self.assertAlmostEqual(parse_distance_au(text), 1.3349)

    def test_missing_table(self):
        with self.assertRaises(HorizonsError):
            parse_distance_au("no table")


class FetchPlanetDataTests(unittest.TestCase):
    @patch("api.jpl_horizons.requests.get")
    def test_success(self, get):
        get.return_value = fake_response(payload={"result": MERCURY_HEADER + EPHEMERIS})
        data = fetch_planet_data("Mercury", DAY)
        self.assertEqual(data, PlanetData(87.969257, 29.6113266375529))
        params = get.call_args.kwargs["params"]
        self.assertEqual(params["COMMAND"], "'199'")
        self.assertEqual(params["CENTER"], "'500@399'")

    @patch("api.jpl_horizons.requests.get")
    def test_earth_has_no_distance(self, get):
        get.return_value = fake_response(payload={"result": EARTH_HEADER + EPHEMERIS})
        data = fetch_planet_data("Earth", DAY)
        self.assertIsNone(data.distance_from_earth_au)
        self.assertIsNone(data.distance_from_earth_km)
        self.assertEqual(get.call_args.kwargs["params"]["CENTER"], "'500@10'")

    @patch("api.jpl_horizons.time.sleep")
    @patch("api.jpl_horizons.requests.get")
    def test_retries_when_server_busy(self, get, _sleep):
        get.side_effect = [
            fake_response(status=503),
            fake_response(payload={"result": MARS_HEADER + EPHEMERIS}),
        ]
        self.assertAlmostEqual(fetch_planet_data("Mars", DAY).orbital_period_days, 686.98)
        self.assertEqual(get.call_count, 2)

    @patch("api.jpl_horizons.time.sleep")
    @patch("api.jpl_horizons.requests.get", return_value=fake_response(status=503))
    def test_gives_up_after_retries(self, get, _sleep):
        with self.assertRaises(HorizonsError):
            fetch_planet_data("Mars", DAY)
        self.assertEqual(get.call_count, 3)

    @patch("api.jpl_horizons.requests.get", side_effect=requests.ConnectionError("offline"))
    def test_no_internet(self, _get):
        with self.assertRaisesRegex(HorizonsError, "เชื่อมต่อ"):
            fetch_planet_data("Mars", DAY)

    @patch("api.jpl_horizons.requests.get")
    def test_api_error_message(self, get):
        get.return_value = fake_response(payload={"error": "bad COMMAND"})
        with self.assertRaisesRegex(HorizonsError, "bad COMMAND"):
            fetch_planet_data("Mars", DAY)


class FetchAllPlanetsTests(unittest.TestCase):
    @patch("api.jpl_horizons.fetch_planet_data")
    def test_collects_results_and_errors(self, fetch_one):
        def fake(planet, _day):
            if planet == "Mars":
                raise HorizonsError("down")
            return PlanetData(100.0, 1.0)

        fetch_one.side_effect = fake
        results, errors = fetch_all_planets(DAY)
        self.assertEqual(len(results), 7)
        self.assertEqual(errors, {"Mars": "down"})


if __name__ == "__main__":
    unittest.main()
