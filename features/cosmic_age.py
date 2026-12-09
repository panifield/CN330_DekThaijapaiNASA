"""Your Cosmic Age — เปรียบเทียบอายุของผู้ใช้บนดาวเคราะห์ทั้ง 8 ดวง."""

from __future__ import annotations

import re
import unicodedata
from datetime import date

# คาบการโคจรรอบดวงอาทิตย์ (sidereal orbital period) หน่วยเป็น "วันบนโลก"
# แหล่งอ้างอิง: NASA Planetary Fact Sheet
# https://nssdc.gsfc.nasa.gov/planetary/factsheet/
PLANET_ORBITAL_PERIODS: dict[str, float] = {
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
_DATE_PATTERN = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")


def parse_birth_date(text: str, today: date) -> date:
    """แปลงข้อความ YYYY-MM-DD เป็น date และตรวจสอบความถูกต้อง.

    Raises:
        ValueError: เมื่อรูปแบบผิด, วันที่ไม่มีอยู่จริง, เป็นวันในอนาคต
            หรือเก่าเกินกว่า MAX_AGE_YEARS ปี
    """
    match = _DATE_PATTERN.match(text.strip())
    if match is None:
        raise ValueError(f"รูปแบบวันที่ไม่ถูกต้อง กรุณากรอกเป็น {DATE_FORMAT_HINT} เช่น 2004-05-12")

    year, month, day = (int(part) for part in match.groups())
    try:
        birth = date(year, month, day)
    except ValueError:
        raise ValueError(f"ไม่มีวันที่ {text.strip()} อยู่จริงในปฏิทิน") from None

    if birth > today:
        raise ValueError("วันเกิดต้องไม่เป็นวันในอนาคต")
    if today.year - birth.year > MAX_AGE_YEARS:
        raise ValueError(f"วันเกิดเก่าเกิน {MAX_AGE_YEARS} ปี กรุณาตรวจสอบอีกครั้ง")
    return birth


def earth_days_since(birth: date, today: date) -> int:
    """จำนวนวันบนโลกนับจากวันเกิดถึงวันนี้."""
    return (today - birth).days


def calculate_planet_ages(days: int) -> dict[str, float]:
    """แปลงจำนวนวันบนโลกเป็นอายุ (จำนวนรอบโคจร) บนดาวแต่ละดวง."""
    return {planet: days / period for planet, period in PLANET_ORBITAL_PERIODS.items()}


def days_until_next_birthday(days: int, planet: str) -> int:
    """อีกกี่วัน (บนโลก) จะครบรอบวันเกิดครั้งถัดไปบนดาวดวงนั้น."""
    period = PLANET_ORBITAL_PERIODS[planet]
    remaining = period - (days % period)
    return max(1, round(remaining))


def split_planet_age(days: int, planet: str) -> tuple[int, int]:
    """แยกอายุบนดาวเป็น (จำนวนปีเต็มของดาว, เศษที่เหลือเป็นวันบนโลก)."""
    full_years, remainder = divmod(days, PLANET_ORBITAL_PERIODS[planet])
    return int(full_years), int(remainder)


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


def format_age_table(days: int, ages: dict[str, float]) -> str:
    """สร้างตารางเปรียบเทียบอายุบนดาวเคราะห์แต่ละดวง."""
    headers = ("ดาวเคราะห์", "อายุบนดาวนั้น", "วันเกิดครั้งถัดไปอีก")
    rows = []
    for planet in ages:
        years, remaining_days = split_planet_age(days, planet)
        rows.append(
            (
                f"{PLANET_THAI_NAMES[planet]} ({planet})",
                f"{years:,} ปี {remaining_days:,} วัน",
                f"{days_until_next_birthday(days, planet):,} วัน",
            )
        )

    widths = [
        max(_display_width(row[column]) for row in [headers, *rows])
        for column in range(len(headers))
    ]
    aligns = ("left", "right", "right")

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
            text = input(f"กรอกวันเกิดของคุณ ({DATE_FORMAT_HINT}) หรือพิมพ์ q เพื่อออก: ")
        except (EOFError, KeyboardInterrupt):
            print()
            return None

        if text.strip().lower() in ("q", "quit", "exit"):
            return None
        try:
            return parse_birth_date(text, today)
        except ValueError as error:
            print(f"  ⚠ {error}\n")


def run_cosmic_age(today: date | None = None) -> None:
    """Entry point ของคำสั่ง `cosmic-age` (เรียกจาก main.py)."""
    today = today or date.today()

    print("\n🪐 YOUR COSMIC AGE — ถ้าคุณเกิดบนดาวดวงอื่น คุณจะอายุเท่าไร?")
    print("=" * 60)

    birth = _ask_birth_date(today)
    if birth is None:
        print("ออกจาก Cosmic Age แล้ว แล้วพบกันใหม่ในจักรวาล ✨")
        return

    days = earth_days_since(birth, today)
    ages = calculate_planet_ages(days)

    print(f"\nเกิดวันที่ {birth.isoformat()} — คุณมีชีวิตบนโลกมาแล้ว {days:,} วัน\n")
    print(format_age_table(days, ages))
    print('* "วัน" ในตารางนับเป็นวันบนโลก')

    mercury_birthdays = int(ages["Mercury"])
    print(f"\n☀ บนดาวพุธ คุณผ่านวันเกิดมาแล้ว {mercury_birthdays:,} ครั้ง!")
    if ages["Neptune"] < 1:
        print("🌊 บนดาวเนปจูน คุณยังไม่ครบ 1 ขวบเลยด้วยซ้ำ (1 ปีของเนปจูน ≈ 165 ปีบนโลก)")
    print()


if __name__ == "__main__":
    run_cosmic_age()
