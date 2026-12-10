"""Your Cosmic Age — เปรียบเทียบอายุของผู้ใช้บนดาวเคราะห์ทั้ง 8 ดวง.

ข้อมูลดาวเคราะห์ (คาบการโคจร + ระยะห่างจากโลกวันนี้) ดึงจาก NASA JPL Horizons API
ผ่าน api/jpl_horizons.py ถ้าดึงไม่สำเร็จจะใช้ค่าสำรองใน FALLBACK_ORBITAL_PERIODS
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date

from api.jpl_horizons import fetch_all_planets

# ค่าสำรองของคาบการโคจร (sidereal orbital period) หน่วย "วันบนโลก"
# ใช้เมื่อเรียก Horizons API ไม่สำเร็จ (ไม่มีอินเทอร์เน็ต / API ล่ม)
# แหล่งอ้างอิง: NASA Planetary Fact Sheet https://nssdc.gsfc.nasa.gov/planetary/factsheet/
FALLBACK_ORBITAL_PERIODS: dict[str, float] = {
    "Mercury": 87.969,
    "Venus": 224.701,
    "Earth": 365.256,
    "Mars": 686.980,
    "Jupiter": 4332.589,
    "Saturn": 10759.22,
    "Uranus": 30685.4,
    "Neptune": 60189.0,
}

PLANET_THAI_NAMES: dict[str, str] = {
    "Mercury": "ดาวพุธ",
    "Venus": "ดาวศุกร์",
    "Earth": "โลก",
    "Mars": "ดาวอังคาร",
    "Jupiter": "ดาวพฤหัสบดี",
    "Saturn": "ดาวเสาร์",
    "Uranus": "ดาวยูเรนัส",
    "Neptune": "ดาวเนปจูน",
}

DATE_FORMAT_HINT = "YYYY-MM-DD"
MAX_AGE_YEARS = 150

# ปี พ.ศ. = ปี ค.ศ. + 543 — ปีที่ >= 2400 ถือว่าเป็น พ.ศ. (ใช้เกณฑ์เดียวกับ birth-year และ compatibility)
BUDDHIST_ERA_OFFSET = 543
BUDDHIST_YEAR_THRESHOLD = 2400

_DATE_PATTERN = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")


@dataclass
class PlanetInfo:
    """ข้อมูลดาวทั้งหมดที่ใช้คำนวณและแสดงผล."""

    periods: dict[str, float]  # คาบการโคจร (วันบนโลก) ของทุกดาว
    distances_km: dict[str, float | None]  # ระยะห่างจากโลกวันนี้ (None = ไม่มีข้อมูล)
    fallback_planets: list[str] = field(default_factory=list)  # ดาวที่ต้องใช้ค่าสำรอง


def parse_birth_date(text: str, today: date) -> date:
    """แปลงข้อความ YYYY-MM-DD เป็น date และตรวจสอบความถูกต้อง.

    รับได้ทั้งปี ค.ศ. และ พ.ศ. — ถ้าปี >= BUDDHIST_YEAR_THRESHOLD จะลบ 543 ให้อัตโนมัติ
    (ลบก่อนสร้าง date เพื่อให้ 29 ก.พ. ตรวจกับปี ค.ศ. ที่ถูกต้อง เช่น 2547 → 2004)

    Raises:
        ValueError: เมื่อรูปแบบผิด, วันที่ไม่มีอยู่จริง, เป็นวันในอนาคต
            หรือเก่าเกินกว่า MAX_AGE_YEARS ปี
    """
    match = _DATE_PATTERN.match(text.strip())
    if match is None:
        raise ValueError(f"รูปแบบวันที่ไม่ถูกต้อง กรุณากรอกเป็น {DATE_FORMAT_HINT} เช่น 2004-05-12 หรือ 2547-05-12")

    year, month, day = (int(part) for part in match.groups())
    if year >= BUDDHIST_YEAR_THRESHOLD:
        year -= BUDDHIST_ERA_OFFSET  # พ.ศ. → ค.ศ.
    try:
        birth = date(year, month, day)
    except ValueError:
        raise ValueError(f"ไม่มีวันที่ {text.strip()} อยู่จริงในปฏิทิน") from None

    if birth > today:
        raise ValueError("วันเกิดต้องไม่เป็นวันในอนาคต")
    if today.year - birth.year > MAX_AGE_YEARS:
        raise ValueError(f"วันเกิดเก่าเกิน {MAX_AGE_YEARS} ปี กรุณาตรวจสอบอีกครั้ง")
    return birth


def load_planet_info(today: date) -> PlanetInfo:
    """ดึงข้อมูลดาวจาก NASA JPL Horizons ดาวไหนดึงไม่สำเร็จใช้ค่าสำรองแทน."""
    fetched, _errors = fetch_all_planets(today)

    periods: dict[str, float] = {}
    distances_km: dict[str, float | None] = {}
    fallback_planets: list[str] = []
    for planet, fallback_period in FALLBACK_ORBITAL_PERIODS.items():
        data = fetched.get(planet)
        if data is None:
            periods[planet] = fallback_period
            distances_km[planet] = None
            fallback_planets.append(planet)
        else:
            periods[planet] = data.orbital_period_days
            distances_km[planet] = data.distance_from_earth_km
    return PlanetInfo(periods, distances_km, fallback_planets)


def earth_days_since(birth: date, today: date) -> int:
    """จำนวนวันบนโลกนับจากวันเกิดถึงวันนี้."""
    return (today - birth).days


def calculate_planet_ages(days: int, periods: dict[str, float]) -> dict[str, float]:
    """แปลงจำนวนวันบนโลกเป็นอายุ (จำนวนรอบโคจร แบบทศนิยม) บนดาวแต่ละดวง."""
    return {planet: days / period for planet, period in periods.items()}


def split_planet_age(days: int, period: float) -> tuple[int, int]:
    """แยกอายุบนดาวเป็น (จำนวนปีเต็มของดาว, เศษที่เหลือเป็นวันบนโลก)."""
    full_years, remainder = divmod(days, period)
    return int(full_years), int(remainder)


def days_until_next_birthday(days: int, period: float) -> int:
    """อีกกี่วัน (บนโลก) จะครบรอบวันเกิดครั้งถัดไปบนดาวดวงนั้น."""
    remaining = period - (days % period)
    return max(1, round(remaining))


def _display_width(text: str) -> int:
    """ความกว้างของข้อความบนจอ โดยไม่นับสระ/วรรณยุกต์ไทยที่ซ้อนบนล่าง."""
    width = 0
    for char in text:
        if unicodedata.category(char) in ("Mn", "Me", "Cf"):
            continue
        width += 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
    return width


def _pad(text: str, width: int, align: str = "left") -> str:
    padding = " " * max(0, width - _display_width(text))
    return text + padding if align == "left" else padding + text


def _format_distance(distance_km: float | None) -> str:
    if distance_km is None:
        return "—"
    return f"{distance_km / 1_000_000:,.1f} ล้าน กม."


def format_age_table(days: int, info: PlanetInfo) -> str:
    """สร้างตารางเปรียบเทียบอายุบนดาวเคราะห์แต่ละดวง."""
    headers = ("ดาวเคราะห์", "อายุบนดาวนั้น", "วันเกิดครั้งถัดไปอีก", "ห่างจากโลกวันนี้")
    rows = []
    for planet, period in info.periods.items():
        years, remaining_days = split_planet_age(days, period)
        rows.append(
            (
                f"{PLANET_THAI_NAMES[planet]} ({planet})",
                f"{years:,} ปี {remaining_days:,} วัน",
                f"{days_until_next_birthday(days, period):,} วัน",
                _format_distance(info.distances_km.get(planet)),
            )
        )

    widths = [
        max(_display_width(row[column]) for row in [headers, *rows])
        for column in range(len(headers))
    ]
    aligns = ("left", "right", "right", "right")

    def render(row: tuple[str, ...]) -> str:
        cells = (_pad(cell, widths[i], aligns[i]) for i, cell in enumerate(row))
        return "| " + " | ".join(cells) + " |"

    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"
    lines = [border, render(headers), border, *(render(row) for row in rows), border]
    return "\n".join(lines)


def _ask_birth_date(today: date) -> date | None:
    """ถามวันเกิดซ้ำจนกว่าจะถูกต้อง คืน None เมื่อผู้ใช้ต้องการออก."""
    while True:
        try:
            text = input(f"กรอกวันเกิดของคุณ ({DATE_FORMAT_HINT} ปี ค.ศ. หรือ พ.ศ.) หรือพิมพ์ q เพื่อออก: ")
        except (EOFError, KeyboardInterrupt):
            print()
            return None

        if text.strip().lower() in ("q", "quit", "exit"):
            return None
        try:
            return parse_birth_date(text, today)
        except ValueError as error:
            print(f"  ⚠ {error}\n")


def _print_data_source(info: PlanetInfo, today: date) -> None:
    total = len(info.periods)
    if not info.fallback_planets:
        print(f"📡 ข้อมูลดาวเคราะห์จาก NASA JPL Horizons API ณ วันที่ {today.isoformat()}")
    elif len(info.fallback_planets) == total:
        print("⚠ ดึงข้อมูลจาก NASA JPL Horizons ไม่สำเร็จ (ตรวจสอบอินเทอร์เน็ต)")
        print("  ใช้คาบการโคจรสำรองจาก NASA Planetary Fact Sheet และไม่แสดงระยะห่างจากโลก")
    else:
        names = ", ".join(PLANET_THAI_NAMES[planet] for planet in info.fallback_planets)
        print(f"📡 ข้อมูลจาก NASA JPL Horizons API ณ วันที่ {today.isoformat()}")
        print(f"⚠ ดึงข้อมูลไม่สำเร็จ {len(info.fallback_planets)} ดวง ({names}) — ใช้ค่าสำรองแทน")


def run_cosmic_age(today: date | None = None) -> None:
    """Entry point ของคำสั่ง `cosmic-age` (เรียกจาก main.py)."""
    today = today or date.today()

    print("\n🪐 YOUR COSMIC AGE — ถ้าคุณเกิดบนดาวดวงอื่น คุณจะอายุเท่าไร?")
    print("=" * 60)

    birth = _ask_birth_date(today)
    if birth is None:
        print("ออกจาก Cosmic Age แล้ว แล้วพบกันใหม่ในจักรวาล ✨")
        return

    print("\nกำลังดึงข้อมูลดาวเคราะห์จาก NASA JPL Horizons ...")
    info = load_planet_info(today)
    days = earth_days_since(birth, today)
    ages = calculate_planet_ages(days, info.periods)

    buddhist_year = birth.year + BUDDHIST_ERA_OFFSET
    print(f"\nเกิดวันที่ {birth.isoformat()} (พ.ศ. {buddhist_year}) — คุณมีชีวิตบนโลกมาแล้ว {days:,} วัน\n")
    print(format_age_table(days, info))
    print('* "วัน" ในตารางนับเป็นวันบนโลก')
    _print_data_source(info, today)

    mercury_birthdays = int(ages["Mercury"])
    print(f"\n☀ บนดาวพุธ คุณผ่านวันเกิดมาแล้ว {mercury_birthdays:,} ครั้ง!")
    neptune_years = info.periods["Neptune"] / info.periods["Earth"]
    print(f"🌊 บนดาวเนปจูน คุณยังไม่ครบ 1 ขวบเลยด้วยซ้ำ (1 ปีของเนปจูน ≈ {neptune_years:.0f} ปีบนโลก)")
    print()


if __name__ == "__main__":
    run_cosmic_age()
