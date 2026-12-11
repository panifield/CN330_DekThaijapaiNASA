"""Command-line entry point for COSMIC YOU."""

from __future__ import annotations

import argparse
from importlib import import_module
from typing import Callable


FEATURES = {
    "cosmic-twin": {
        "description": "ทำแบบทดสอบเพื่อค้นหา Cosmic Twin ของคุณ",
        "module": "features.cosmic_twin",
        "function": "run_cosmic_twin",
    },
    "birth-year": {
        "description": "ดูภาพดาราศาสตร์จาก NASA ตามวันเกิดของคุณ",
        "module": "features.birth_year",
        "function": "run_birth_year",
    },
    "compatibility": {
        "description": "วิเคราะห์ Cosmic Compatibility ของคนสองคน",
        "module": "features.compatibility",
        "function": "run_compatibility",
    },
    "cosmic-age": {
        "description": "เปรียบเทียบอายุของคุณบนดาวเคราะห์ทั้ง 8 ดวง",
        "module": "features.cosmic_age",
        "function": "run_cosmic_age",
    },
}


USAGE_GUIDE = """
COSMIC YOU — คู่มือคำสั่ง CLI
===============================

เริ่มต้นบนเครื่อง (Python)
  1. python3 -m venv .venv
  2. source .venv/bin/activate             # Windows: .venv\\Scripts\\Activate.ps1
  3. python3 -m pip install -r requirements.txt
  4. cp .env.example .env                   # ใส่ NASA_API_KEY สำหรับข้อมูล NeoWs แบบสด

คำสั่ง Python
  python3 main.py help                       แสดงคู่มือนี้
  python3 main.py list                       แสดงรายการฟีเจอร์
  python3 main.py cosmic-twin                Quiz ดาวคู่ใจ 9 ดวงจากข้อมูล NASA NeoWs
  python3 main.py birth-year                 ภาพ APOD ตามวันเกิด
  python3 main.py compatibility              ความเข้ากันได้ของวันเกิด 2 คน
  python3 main.py cosmic-age                 อายุบนดาวเคราะห์ 8 ดวง

คำสั่ง Docker
  docker compose build                       สร้าง image และติดตั้ง dependencies
  docker compose build --no-cache            สร้างใหม่ทั้งหมด ใช้สำหรับ final test
  docker compose run --rm app help           แสดงคู่มือผ่าน container
  docker compose run --rm app list           แสดงรายการฟีเจอร์ผ่าน container
  docker compose run --rm app cosmic-twin    เล่น Quiz ผ่าน container
  docker compose run --rm app birth-year     ใช้ Birth Year ผ่าน container
  docker compose run --rm app compatibility  ใช้ Compatibility ผ่าน container
  docker compose run --rm app cosmic-age     ใช้ Cosmic Age ผ่าน container

หมายเหตุ
  - ใช้ `docker compose run --rm` สำหรับทุกฟีเจอร์ เพราะโปรแกรมรับ input
    จากคีย์บอร์ด; `--rm` จะลบ container ชั่วคราวหลังจบงาน
  - ไม่จำเป็นต้องมี .env เพื่อรันทุกคำสั่ง แต่ Cosmic Twin จะใช้ข้อมูลตัวอย่าง
    แทนข้อมูลสดหากไม่มี NASA_API_KEY หรือเชื่อมต่อ NeoWs ไม่ได้
  - ห้าม commit ไฟล์ .env หรือ API key ขึ้น GitHub
""".strip()


def build_parser() -> argparse.ArgumentParser:
    """Create the shared CLI parser."""
    parser = argparse.ArgumentParser(
        prog="cosmic-you",
        description="COSMIC YOU — สำรวจจักรวาลในแบบของคุณ",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="ใช้ 'python3 main.py help' เพื่อดูคู่มือ Python และ Docker แบบเต็ม",
    )
    subcommands = parser.add_subparsers(dest="command", title="คำสั่งที่ใช้ได้")

    subcommands.add_parser("help", help="แสดงคำสั่งและวิธีใช้งาน")
    subcommands.add_parser("list", help="แสดงรายการฟีเจอร์และชนิดข้อมูล")

    for name, feature in FEATURES.items():
        subcommands.add_parser(name, help=feature["description"])

    return parser


def show_feature_list() -> None:
    """Print the features available in the application."""
    print("\nฟีเจอร์ของ COSMIC YOU")
    print("=" * 30)
    for name, feature in FEATURES.items():
        print(f"- {name:<15} {feature['description']}")
    print()


def show_usage_guide() -> None:
    """Print the complete local and Docker command guide."""
    print(f"\n{USAGE_GUIDE}\n")


def run_feature(command: str) -> int:
    """Load a feature module only when the user selects its command."""
    feature = FEATURES[command]

    try:
        module = import_module(feature["module"])
    except ModuleNotFoundError as error:
        if error.name == feature["module"]:
            print(f"ฟีเจอร์ '{command}' กำลังอยู่ระหว่างพัฒนา โปรดลองใหม่ภายหลัง")
            return 1
        raise

    function: Callable[[], None] | None = getattr(module, feature["function"], None)
    if function is None:
        print(f"ฟีเจอร์ '{command}' ยังไม่มีฟังก์ชัน {feature['function']}()")
        return 1

    function()
    return 0


def main() -> int:
    """Run the COSMIC YOU command-line interface."""
    parser = build_parser()
    arguments = parser.parse_args()

    if arguments.command is None:
        parser.print_help()
        return 0
    if arguments.command == "help":
        show_usage_guide()
        return 0
    if arguments.command == "list":
        show_feature_list()
        return 0

    return run_feature(arguments.command)


if __name__ == "__main__":
    raise SystemExit(main())
