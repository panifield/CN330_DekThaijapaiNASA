"""ตัวเรียก NASA JPL Horizons API สำหรับฟีเจอร์ Cosmic Compatibility.

ขอ "ตำแหน่งบนท้องฟ้า" ของดวงจันทร์และดาว 8 ดวง (มองจากใจกลางโลก) ณ เวลาเกิดของแต่ละคน
ไม่ต้องใช้ API key — เอกสาร: https://ssd-api.jpl.nasa.gov/doc/horizons.html

- ต่อดาว 1 request และส่งเวลาเกิดของทุกคนไปพร้อมกันใน TLIST → ใช้ 9 request ต่อการคำนวณ 1 ครั้ง
- ได้ค่า RA/Dec แบบ astrometric ในกรอบอ้างอิง ICRF (กรอบเดียวกันทุกวันที่ จึงเอามาเทียบมุมข้ามวันได้)

แยกจาก api/jpl_horizons.py (ของ Cosmic Age) เพราะขอข้อมูลคนละชนิด
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import requests

HORIZONS_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"
REQUEST_TIMEOUT_SECONDS = 10
# Horizons ปฏิเสธ (503) ถ้ายิงพร้อมกันมากเกินไป จึงส่งทีละ 2
MAX_PARALLEL_REQUESTS = 2

# รหัสวัตถุในระบบของ Horizons (x99 = ตัวดาว ไม่ใช่ barycenter, 301 = ดวงจันทร์)
BODY_IDS: dict[str, str] = {
    "Moon": "301",
    "Mercury": "199",
    "Venus": "299",
    "Mars": "499",
    "Jupiter": "599",
    "Saturn": "699",
    "Uranus": "799",
    "Neptune": "899",
    "Pluto": "999",
}

GEOCENTER = "500@399"  # มองจากใจกลางโลก

# ตำแหน่งบนท้องฟ้า: (RA องศา, Dec องศา)
SkyPosition = tuple[float, float]


class HorizonsPositionError(Exception):
    """ขอตำแหน่งดาวจาก Horizons ไม่สำเร็จ หรืออ่านผลลัพธ์ไม่ได้."""


def julian_day(moment: datetime) -> float:
    """แปลงเวลา (ต้องระบุ timezone) เป็น Julian Day แบบ UT ที่ Horizons ใช้."""
    if moment.tzinfo is None:
        raise ValueError("moment ต้องระบุ timezone")
    return 2440587.5 + moment.timestamp() / 86400  # 2440587.5 = JD ของ 1970-01-01 00:00 UTC


def _format_jd(jd: float) -> str:
    # ทศนิยม 6 ตำแหน่ง ≈ ละเอียดระดับ 0.1 วินาที
    return f"{jd:.6f}"


def build_params(body: str, jd_texts: list[str]) -> dict[str, str]:
    """สร้าง query parameter สำหรับขอ RA/Dec ของดาว 1 ดวง ณ หลายเวลา."""
    return {
        "format": "json",
        "COMMAND": f"'{BODY_IDS[body]}'",
        "OBJ_DATA": "'NO'",
        "MAKE_EPHEM": "'YES'",
        "EPHEM_TYPE": "'OBSERVER'",
        "CENTER": f"'{GEOCENTER}'",
        "TLIST": " ".join(f"'{text}'" for text in jd_texts),
        "TLIST_TYPE": "'JD'",
        "TIME_TYPE": "'UT'",
        "QUANTITIES": "'1'",  # 1 = Astrometric RA & Dec (ICRF)
        "ANG_FORMAT": "'DEG'",  # เป็นองศาทศนิยม ไม่ใช่ ชั่วโมง:นาที:วินาที
        "CSV_FORMAT": "'YES'",
        "EXTRA_PREC": "'YES'",
    }


def parse_positions(result_text: str) -> list[SkyPosition]:
    """ดึง (RA, Dec) ทุกแถวจากตาราง ephemeris (ระหว่าง $$SOE กับ $$EOE)."""
    start = result_text.find("$$SOE")
    end = result_text.find("$$EOE")
    if start == -1 or end == -1:
        raise HorizonsPositionError("ไม่พบตาราง ephemeris ในข้อมูลจาก Horizons")

    positions = []
    # แถวตัวอย่าง: " 2006-Feb-23 05:00:00.000, , , 267.758173765, -28.610950052,"
    for line in result_text[start + 5 : end].splitlines():
        if not line.strip():
            continue
        fields = [field.strip() for field in line.split(",")]
        try:
            positions.append((float(fields[3]), float(fields[4])))
        except (IndexError, ValueError):
            raise HorizonsPositionError(f"อ่านตำแหน่งจากข้อมูล Horizons ไม่ได้: {line.strip()}") from None

    if not positions:
        raise HorizonsPositionError("ตาราง ephemeris จาก Horizons ว่างเปล่า")
    return positions


def _request(params: dict[str, str]) -> str:
    """เรียก API 1 ครั้ง แล้วคืนข้อความผลลัพธ์ (ไม่ลองใหม่ ถ้าล้มเหลว compatibility จะคำนวณเองแทน)."""
    try:
        response = requests.get(HORIZONS_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        payload = response.json()
    except requests.Timeout:
        raise HorizonsPositionError("Horizons ตอบช้าเกินไป") from None
    except requests.ConnectionError:
        raise HorizonsPositionError("เชื่อมต่ออินเทอร์เน็ตไม่ได้") from None
    except requests.HTTPError:
        raise HorizonsPositionError(f"Horizons ตอบกลับด้วยรหัส {response.status_code}") from None
    except (requests.RequestException, ValueError):
        raise HorizonsPositionError("อ่านข้อมูลจาก Horizons ไม่ได้") from None

    if payload.get("error"):
        raise HorizonsPositionError(f"Horizons แจ้งข้อผิดพลาด: {payload['error']}")
    result = payload.get("result")
    if not isinstance(result, str):
        raise HorizonsPositionError("ข้อมูลจาก Horizons ไม่มีผลลัพธ์")
    return result


def fetch_body_positions(body: str, moments: list[datetime]) -> list[SkyPosition]:
    """ขอตำแหน่งของดาว 1 ดวง ณ ทุกเวลาใน moments (คืนตามลำดับเดียวกับ moments).

    Raises:
        HorizonsPositionError: เมื่อเชื่อมต่อไม่ได้, API ตอบ error หรืออ่านผลลัพธ์ไม่ได้
    """
    jd_texts = [_format_jd(julian_day(moment)) for moment in moments]
    # Horizons ไม่รับเวลาซ้ำใน TLIST และตอบกลับเรียงตามเวลา จึงตัดตัวซ้ำและเรียงก่อนส่ง
    unique = sorted(set(jd_texts), key=float)
    positions = parse_positions(_request(build_params(body, unique)))
    if len(positions) != len(unique):
        raise HorizonsPositionError(
            f"Horizons ตอบกลับ {len(positions)} แถว แต่ขอไป {len(unique)} เวลา"
        )
    by_time = dict(zip(unique, positions))
    return [by_time[text] for text in jd_texts]


def fetch_sky_positions(moments: list[datetime]) -> dict[str, list[SkyPosition]]:
    """ขอตำแหน่งของดวงจันทร์และดาวทั้ง 8 ดวง ณ ทุกเวลาใน moments (ทีละ 2 request พร้อมกัน).

    คืน {"Moon": [ตำแหน่งของคนที่ 1, คนที่ 2, ...], "Mercury": [...], ...}
    ถ้าดาวดวงใดล้มเหลว จะยกเลิกที่เหลือแล้ว raise ทันที (ไม่คืนข้อมูลครึ่ง ๆ กลาง ๆ)

    Raises:
        HorizonsPositionError: เมื่อดาวดวงใดดวงหนึ่งขอข้อมูลไม่สำเร็จ
    """
    executor = ThreadPoolExecutor(max_workers=MAX_PARALLEL_REQUESTS)
    try:
        futures = {body: executor.submit(fetch_body_positions, body, moments) for body in BODY_IDS}
        return {body: future.result() for body, future in futures.items()}
    finally:
        # ถ้ามี error ตรงกลาง ให้ยกเลิก request ที่ยังไม่ได้เริ่ม ไม่ต้องรอให้ครบ 9 ดวง
        executor.shutdown(wait=True, cancel_futures=True)
