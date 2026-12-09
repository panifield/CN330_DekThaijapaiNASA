"""ตัวเรียก NASA JPL Horizons API สำหรับฟีเจอร์ Cosmic Age.

Horizons เป็นบริการของ NASA Jet Propulsion Laboratory ให้ข้อมูลดาวเคราะห์แบบปัจจุบัน
ไม่ต้องใช้ API key — เอกสาร: https://ssd-api.jpl.nasa.gov/doc/horizons.html

ต่อดาว 1 request (EPHEM_TYPE=OBSERVER, มองจากโลก) จะได้ 2 อย่าง:
1. ส่วนหัว "physical data" ที่มีคาบการโคจรเฉลี่ย (Sidereal orbit period) หน่วยวัน
2. ตาราง ephemeris ที่มีระยะห่างจากโลก (delta) หน่วย AU ในวันที่ขอ
"""

from __future__ import annotations

import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date, timedelta

import requests

HORIZONS_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"
REQUEST_TIMEOUT_SECONDS = 15
# Horizons ตอบ 503 ถ้ายิงพร้อมกันมากเกินไป (ทดสอบแล้ว 4 พร้อมกันโดนปฏิเสธ, 2 ผ่าน)
MAX_PARALLEL_REQUESTS = 2
MAX_RETRIES = 2
RETRY_DELAY_SECONDS = 1.0
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}
KM_PER_AU = 149_597_870.7

# รหัสดาวเคราะห์ในระบบของ Horizons (x99 = ตัวดาว ไม่ใช่ barycenter)
PLANET_IDS: dict[str, str] = {
    "Mercury": "199",
    "Venus": "299",
    "Earth": "399",
    "Mars": "499",
    "Jupiter": "599",
    "Saturn": "699",
    "Uranus": "799",
    "Neptune": "899",
}

GEOCENTER = "500@399"  # มองจากใจกลางโลก
SUN_CENTER = "500@10"  # มองจากใจกลางดวงอาทิตย์ (ใช้กับโลก เพราะวัดระยะโลกจากโลกไม่ได้)

# หัวข้อคาบการโคจรแต่ละดาวเขียนไม่เหมือนกัน เช่น
#   "Sidereal orb. per.    = 87.969257  d"
#   "Sidereal orb. per., d = 224.70079922"
#   "Mean sidereal orb per =  686.98 d"
#   "Sidereal orbit period  = 60189 d"
# จึงจับทุกแบบ แล้วเลือกเฉพาะค่าที่หน่วยเป็นวัน (d)
_ORBITAL_PERIOD_PATTERN = re.compile(
    r"orb(?:it|\.)?\s*per(?:iod|\.)?(?P<label_unit>,\s*[dy])?\s*=\s*"
    r"(?P<value>\d+(?:\.\d+)?)[ \t]*(?P<unit>yr|y|d)?\b",
    re.IGNORECASE,
)
_NUMBER_PATTERN = re.compile(r"^-?\d+(?:\.\d+)?(?:E[+-]?\d+)?$", re.IGNORECASE)


class HorizonsError(Exception):
    """เรียก Horizons API ไม่สำเร็จ หรืออ่านผลลัพธ์ไม่ได้."""


@dataclass(frozen=True)
class PlanetData:
    """ข้อมูลของดาว 1 ดวงที่ได้จาก Horizons."""

    orbital_period_days: float
    distance_from_earth_au: float | None  # None สำหรับโลก

    @property
    def distance_from_earth_km(self) -> float | None:
        if self.distance_from_earth_au is None:
            return None
        return self.distance_from_earth_au * KM_PER_AU


def parse_orbital_period_days(result_text: str) -> float:
    """ดึงคาบการโคจร (หน่วยวัน) จากส่วนหัว physical data ของ Horizons."""
    for match in _ORBITAL_PERIOD_PATTERN.finditer(result_text):
        label_unit = (match.group("label_unit") or "").strip(", ").lower()
        unit = (match.group("unit") or label_unit).lower()
        if unit == "d":
            return float(match.group("value"))
    raise HorizonsError("ไม่พบคาบการโคจรในข้อมูลจาก Horizons")


def parse_distance_au(result_text: str) -> float:
    """ดึงระยะห่างจากผู้สังเกต (delta, AU) จากแถวแรกของตาราง ephemeris."""
    start = result_text.find("$$SOE")
    end = result_text.find("$$EOE")
    if start == -1 or end == -1:
        raise HorizonsError("ไม่พบตาราง ephemeris ในข้อมูลจาก Horizons")

    rows = [line for line in result_text[start + 5 : end].splitlines() if line.strip()]
    if not rows:
        raise HorizonsError("ตาราง ephemeris จาก Horizons ว่างเปล่า")

    # แถวตัวอย่าง: " 2026-Dec-09 00:00     1.33494423418190  20.1522690"
    # ข้าม วันที่ + เวลา แล้วเอาตัวเลขตัวแรก (delta) — สัญลักษณ์อย่าง * หรือ m จะถูกข้ามไป
    tokens = rows[0].split()[2:]
    numbers = [token for token in tokens if _NUMBER_PATTERN.match(token)]
    if not numbers:
        raise HorizonsError("อ่านระยะห่างจากข้อมูล Horizons ไม่ได้")
    return float(numbers[0])


def _build_params(planet: str, on_date: date) -> dict[str, str]:
    center = SUN_CENTER if planet == "Earth" else GEOCENTER
    return {
        "format": "json",
        "COMMAND": f"'{PLANET_IDS[planet]}'",
        "OBJ_DATA": "'YES'",
        "MAKE_EPHEM": "'YES'",
        "EPHEM_TYPE": "'OBSERVER'",
        "CENTER": f"'{center}'",
        "START_TIME": f"'{on_date.isoformat()}'",
        "STOP_TIME": f"'{(on_date + timedelta(days=1)).isoformat()}'",
        "STEP_SIZE": "'1d'",
        "QUANTITIES": "'20'",  # 20 = ระยะห่างจากผู้สังเกต (delta) และความเร็วเข้า/ออก
    }


def fetch_planet_data(planet: str, on_date: date) -> PlanetData:
    """เรียก Horizons 1 ครั้ง เพื่อเอาคาบการโคจรและระยะห่างจากโลกของดาว 1 ดวง.

    Raises:
        HorizonsError: เมื่อเชื่อมต่อไม่ได้, API ตอบ error หรืออ่านผลลัพธ์ไม่ได้
    """
    try:
        for attempt in range(MAX_RETRIES + 1):
            response = requests.get(
                HORIZONS_URL,
                params=_build_params(planet, on_date),
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            if response.status_code not in RETRYABLE_STATUS_CODES or attempt == MAX_RETRIES:
                break
            time.sleep(RETRY_DELAY_SECONDS * (attempt + 1))  # server ยุ่ง รอแล้วลองใหม่
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as error:
        raise HorizonsError(f"เชื่อมต่อ NASA JPL Horizons ไม่ได้ ({error.__class__.__name__})") from error
    except ValueError as error:
        raise HorizonsError("ข้อมูลที่ได้จาก Horizons ไม่ใช่ JSON") from error

    if "error" in payload:
        raise HorizonsError(f"Horizons ตอบกลับว่าเกิดข้อผิดพลาด: {payload['error']}")
    result_text = payload.get("result", "")

    period = parse_orbital_period_days(result_text)
    distance = None if planet == "Earth" else parse_distance_au(result_text)
    return PlanetData(orbital_period_days=period, distance_from_earth_au=distance)


def fetch_all_planets(on_date: date) -> tuple[dict[str, PlanetData], dict[str, str]]:
    """ดึงข้อมูลดาวทั้ง 8 ดวงพร้อมกัน (สูงสุด MAX_PARALLEL_REQUESTS request ในเวลาเดียวกัน).

    Returns:
        (ข้อมูลของดาวที่ดึงสำเร็จ, ข้อความ error ของดาวที่ดึงไม่สำเร็จ)
    """
    results: dict[str, PlanetData] = {}
    errors: dict[str, str] = {}

    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_REQUESTS) as pool:
        futures = {planet: pool.submit(fetch_planet_data, planet, on_date) for planet in PLANET_IDS}
        for planet, future in futures.items():
            try:
                results[planet] = future.result()
            except HorizonsError as error:
                errors[planet] = str(error)
    return results, errors
