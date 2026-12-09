"""Cosmic Compatibility — วิเคราะห์ความเข้ากันได้ของคนสองคนจากวันเกิด

หลักการ:
    1. ดาวประจำตัว = ดาวเคราะห์ที่อยู่ใกล้ดวงจันทร์ที่สุดบนท้องฟ้า ณ วันเกิด
       (ดวงจันทร์โคจรรอบโลกราว 27 วัน ระหว่างทางจะเคลื่อนผ่านดาวเคราะห์ทีละดวง)
    2. gap = ดาวของสองคนห่างกันกี่ลำดับ (นับจากดวงอาทิตย์) → เลือกช่วงคะแนนและชื่อผลลัพธ์
    3. ตัวเลขในช่วง = ดูว่าดวงจันทร์ตอนสองคนเกิดอยู่ห่างกันกี่องศา ยิ่งใกล้ยิ่งได้คะแนนสูง

คำนวณด้วยไลบรารี astronomy-engine (pip install astronomy-engine)
ผลตรงกับข้อมูล NASA JPL Horizons (ต่างกันราว 0.001°)

main.py จะเรียกฟังก์ชัน run_compatibility() ของไฟล์นี้
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import date

import astronomy

# ดาวที่เป็นไปได้ เรียงตามระยะห่างจากดวงอาทิตย์ (ไม่มีโลก เพราะเรามองจากโลก)
PLANETS = [
    ("Mercury", "ดาวพุธ", "ช่างพูด หัวไว อยากรู้อยากเห็น"),
    ("Venus", "ดาวศุกร์", "มีเสน่ห์ รักสวยรักงาม ใส่ใจคน"),
    ("Mars", "ดาวอังคาร", "กล้าได้กล้าเสีย ไฟแรง เป็นผู้นำ"),
    ("Jupiter", "ดาวพฤหัสบดี", "มองโลกแง่ดี ใจใหญ่ เพื่อนเยอะ"),
    ("Saturn", "ดาวเสาร์", "จริงจัง รับผิดชอบ พึ่งพาได้"),
    ("Uranus", "ดาวยูเรนัส", "แปลกแหวกแนว ไอเดียล้ำ รักอิสระ"),
    ("Neptune", "ดาวเนปจูน", "ช่างฝัน มีศิลปะ อ่านใจคนเก่ง"),
    ("Pluto", "ดาวพลูโต", "ลึกลับ ลึกซึ้ง ใจแข็ง"),
]
PLANET_BODIES = [getattr(astronomy.Body, name) for name, _, _ in PLANETS]

# เขตเวลาไทย UTC+7
THAI_UTC_OFFSET_HOURS = 7
# เวลาที่ใช้คำนวณตำแหน่งดาวของทุกคน (ไม่ถามเวลาเกิด) — เที่ยงวันเวลาไทย
BIRTH_TIME = (12, 0)
# ปีเกิดต่ำสุดที่รับ
MIN_BIRTH_YEAR = 1900

# Config: แก้ตัวเลขหรือข้อความได้ที่นี่โดยไม่ต้องแตะสูตร
# ช่วงคะแนนตาม gap: เรียงจาก gap น้อยไปมาก ใช้แถวแรกที่ gap <= max_gap
SCORE_RANGES = [
    {"max_gap": 0, "min": 80, "max": 100, "result_id": "cosmic_duo"},
    {"max_gap": 1, "min": 70, "max": 79, "result_id": "orbit_neighbors"},
    {"max_gap": 2, "min": 60, "max": 69, "result_id": "gravity_pull"},
    {"max_gap": 4, "min": 50, "max": 59, "result_id": "comet_crossing"},
    {"max_gap": 7, "min": 40, "max": 49, "result_id": "opposite_poles"},
]

# ข้อความผลลัพธ์ อ้างอิงด้วย result_id
RESULT_TEXTS = {
    "cosmic_duo": {
        "title": "Cosmic Duo คู่ดาวแฝด 💫",
        "description": (
            "ดวงจันทร์ตอนที่พวกคุณเกิดแวะเยี่ยมดาวดวงเดียวกัน เหมือนพลูโตกับคารอน"
            "ที่หมุนรอบจุดเดียวกัน คิดอะไรก็รู้ใจกันโดยไม่ต้องพูด"
        ),
    },
    "orbit_neighbors": {
        "title": "Orbit Neighbors คู่ดาวเพื่อนบ้าน 🪐",
        "description": "ดาวของพวกคุณโคจรติดกัน ไปมาหาสู่ได้ง่าย เข้าใจกันเร็ว มีเรื่องคุยไม่หมด",
    },
    "gravity_pull": {
        "title": "Gravity Pull คู่แรงดึงดูด 🌍",
        "description": (
            "อยู่ห่างกันพอดี ไม่ชนกันแต่ก็ไม่หลุดวงโคจร "
            "ต่างคนต่างมีพื้นที่ของตัวเองแล้วกลับมาเจอกันเสมอ"
        ),
    },
    "comet_crossing": {
        "title": "Comet Crossing คู่ดาวหางพาดผ่าน ☄️",
        "description": "โลกของพวกคุณต่างกันพอสมควร แต่ทุกครั้งที่เจอกันจะได้เรียนรู้อะไรใหม่ ๆ",
    },
    "opposite_poles": {
        "title": "Opposite Poles คู่ขั้วตรงข้าม 🌌",
        "description": (
            "อยู่คนละฟากระบบสุริยะ ต่างกันสุดขั้วแต่ดึงดูดกันแบบแปลก ๆ "
            "และมักเติมสิ่งที่อีกฝ่ายขาด"
        ),
    },
}


@dataclass
class BirthInfo:
    """ข้อมูลท้องฟ้า ณ วันเกิดของหนึ่งคน"""
    birth: date
    planet_index: int
    moon: astronomy.Vector       # ตำแหน่งดวงจันทร์ (มองจากศูนย์กลางโลก)
    planet_angle: float          # ดาวประจำตัวห่างจากดวงจันทร์กี่องศา

    @property
    def planet_name(self) -> str:
        return PLANETS[self.planet_index][0]

    @property
    def planet_thai(self) -> str:
        return PLANETS[self.planet_index][1]

    @property
    def planet_trait(self) -> str:
        return PLANETS[self.planet_index][2]


# การรับและตรวจสอบวันเกิด

def parse_birth_date(text: str) -> date:
    """แปลงข้อความวันเกิดรูปแบบ DD/MM/YYYY เป็น date

    รับตัวคั่นได้หลายแบบ เช่น 23/02/2006, 23-02-2006, 23.02.2006, 23 02 2006
    รับได้ทั้งปี ค.ศ. และ พ.ศ. (ถ้าปีเกิน 2400 จะลบ 543 ให้อัตโนมัติ)
    ถ้ากรอกผิดจะ raise ValueError พร้อมข้อความภาษาไทยที่บอกว่าผิดตรงไหน
    """
    parts = re.findall(r"\d+", text)
    if len(parts) != 3:
        raise ValueError("กรอกข้อมูลในรูปแบบ วัน/เดือน/ปี เช่น 27/02/2006")

    day, month, year = (int(part) for part in parts)
    if year > 2400:
        year -= 543  # พ.ศ. → ค.ศ.

    try:
        birth = date(year, month, day)
    except ValueError:
        raise ValueError("ไม่พบวันที่นี้มีอยู่จริงในปฏิทิน") from None

    if birth > date.today():
        raise ValueError("ไม่พบวันเกิดข้างต้น")
    if birth.year < MIN_BIRTH_YEAR:
        raise ValueError(f"กรุณากรอกปีเกิดตั้งแต่ {MIN_BIRTH_YEAR} เป็นต้นไป")

    return birth


def ask_birth(label: str) -> date:
    """ถามวันเกิดซ้ำจนกว่าผู้ใช้จะกรอกถูก"""
    while True:
        text = input(f"วันเกิดของ{label} (DD/MM/YYYY): ").strip()
        try:
            return parse_birth_date(text)
        except ValueError as error:
            print(f"  ⚠️  {error} กรุณากรอกใหม่อีกครั้งนะ")


# คำนวณตำแหน่งดาว

def to_astronomy_time(birth: date) -> astronomy.Time:
    """แปลงวันเกิด (เที่ยงวันเวลาไทย) เป็นเวลา UTC สำหรับ astronomy-engine"""
    hour, minute = BIRTH_TIME
    local = astronomy.Time.Make(birth.year, birth.month, birth.day, hour, minute, 0)
    return local.AddDays(-THAI_UTC_OFFSET_HOURS / 24)


def birth_info(birth: date) -> BirthInfo:
    """หาดาวประจำตัว: ดาวเคราะห์ที่อยู่ใกล้ดวงจันทร์ที่สุดบนท้องฟ้า ณ วันเกิด"""
    t = to_astronomy_time(birth)
    moon = astronomy.GeoVector(astronomy.Body.Moon, t, True)

    angles = [
        astronomy.AngleBetween(moon, astronomy.GeoVector(body, t, True))
        for body in PLANET_BODIES
    ]
    best = min(range(len(angles)), key=angles.__getitem__)

    return BirthInfo(
        birth=birth,
        planet_index=best,
        moon=moon,
        planet_angle=angles[best],
    )


# สูตรคะแนนและเกณฑ์ผลลัพธ์

def score_range(gap: int) -> dict:
    """เลือกแถวช่วงคะแนนจาก gap (0–7)"""
    if gap < 0:
        raise ValueError(f"gap ต้องอยู่ระหว่าง 0–7 แต่ได้ {gap}")
    for row in SCORE_RANGES:
        if gap <= row["max_gap"]:
            return row
    raise ValueError(f"gap ต้องอยู่ระหว่าง 0–7 แต่ได้ {gap}")


def score_from(gap: int, moon_angle: float) -> int:
    """คะแนน = สูงสุดของช่วง − round((สูงสุด − ต่ำสุด) × มุมดวงจันทร์ / 180)

    ปัด .5 ขึ้นเสมอ (แบบ Math.round ของ JS) ไม่ใช้ round() ของ Python
    เพราะ round() ปัด .5 ไปหาเลขคู่ ทำให้ผลไม่ตรงกับ spec
    """
    row = score_range(gap)
    low, high = row["min"], row["max"]
    return high - math.floor((high - low) * moon_angle / 180 + 0.5)


def calculate_compatibility(a: BirthInfo, b: BirthInfo) -> dict:
    """คำนวณผลทั้งหมด แยกจากส่วนแสดงผล เพื่อให้ทดสอบได้ง่าย

    ไม่มีการสุ่ม ข้อมูลเดิมได้ผลเดิมเสมอ และสลับ a กับ b ได้ผลเท่าเดิม
    """
    gap = abs(a.planet_index - b.planet_index)
    moon_angle = astronomy.AngleBetween(a.moon, b.moon)  # 0–180°
    result_id = score_range(gap)["result_id"]
    text = RESULT_TEXTS[result_id]

    return {
        "score": score_from(gap, moon_angle),
        "gap": gap,
        "moonAngle": moon_angle,
        "resultId": result_id,
        "title": text["title"],
        "description": text["description"],
    }


# แสดงผล

def show_person(label: str, info: BirthInfo) -> None:
    print(f"  {label}: {info.planet_name} {info.planet_thai}")
    print(f"     อยู่ห่างดวงจันทร์ {info.planet_angle:.1f}° ตอนเกิด · {info.planet_trait}")


def show_result(a: BirthInfo, b: BirthInfo, result: dict) -> None:
    print("\n" + "=" * 52)
    print("  🔭 COSMIC COMPATIBILITY RESULT")
    print("=" * 52)
    show_person("คุณ", a)
    show_person("เพื่อน", b)
    print("-" * 52)
    print(f"  ดาวห่างกัน {result['gap']} ลำดับ · ดวงจันทร์ห่างกัน {result['moonAngle']:.1f}°")
    print(f"  ความเข้ากันได้: {result['score']}%")
    print(f"  ผลลัพธ์: {result['title']}")
    print(f"  {result['description']}")
    print("=" * 52)
    print("  * Cosmic Compatibility ทำขึ้นเพื่อความสนุก ไม่ใช่คำทำนายนะคับ")
    print()


# จุดเริ่มต้นของฟีเจอร์ (main.py เรียกฟังก์ชันนี้)

def run_compatibility() -> None:
    """ถามวันเกิดสองคน คำนวณ แล้วแสดงผล"""
    print("\n🌠 Cosmic Compatibility")
    print("ตอนคุณเกิด มีดาวดวงหนึ่งอยู่เคียงข้างดวงจันทร์")
    print("มาดูกันว่าดาวของคุณกับเพื่อนเข้ากันแค่ไหน\n")

    a = birth_info(ask_birth("คุณ"))
    b = birth_info(ask_birth("เพื่อน"))

    show_result(a, b, calculate_compatibility(a, b))


# ทำให้ทดสอบไฟล์นี้เดี่ยว ๆ ได้ด้วย: python -m features.compatibility
if __name__ == "__main__":
    run_compatibility()
