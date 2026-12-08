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


def build_parser() -> argparse.ArgumentParser:
    """Create the shared CLI parser."""
    parser = argparse.ArgumentParser(
        prog="cosmic-you",
        description="COSMIC YOU — สำรวจจักรวาลในแบบของคุณ",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="ใช้ 'python main.py help' เพื่อดูคำสั่งทั้งหมด",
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

    if arguments.command in (None, "help"):
        parser.print_help()
        return 0
    if arguments.command == "list":
        show_feature_list()
        return 0

    return run_feature(arguments.command)


if __name__ == "__main__":
    raise SystemExit(main())
