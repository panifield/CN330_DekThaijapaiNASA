from datetime import date, datetime
from html.parser import HTMLParser

from api.nasa_api import APOD_START_DATE, NasaApiError, NoDataError, get_apod

APOD_START = datetime.strptime(APOD_START_DATE, "%Y-%m-%d").date()


class _ExplanationParser(HTMLParser):
    """Extract explanation text while preserving block boundaries."""

    _BLOCK_TAGS = {
        "address", "article", "blockquote", "br", "dd", "div", "dl", "dt",
        "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2",
        "h3", "h4", "h5", "h6", "header", "hr", "li", "main", "nav", "ol",
        "p", "pre", "section", "table", "tbody", "td", "th", "thead", "tr",
        "ul",
    }

    def __init__(self) -> None:
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs) -> None:
        if tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag) -> None:
        if tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data) -> None:
        self.parts.append(data)


def _plain_text_explanation(explanation: str) -> str:
    parser = _ExplanationParser()
    parser.feed(explanation)
    lines = (" ".join(line.split()) for line in "".join(parser.parts).splitlines())
    return "\n".join(line for line in lines if line)


class BeforeApodError(NoDataError):
    """วันเกิดอยู่ก่อนวันที่ APOD เริ่มมีข้อมูล"""


def parse_birthday(text: str) -> date:
    """แปลงข้อความเป็นวันเกิด รองรับ YYYY-MM-DD และ DD/MM/YYYY
    รองรับปี พ.ศ. (ปี >= 2400 จะลบ 543 ให้อัตโนมัติ)
    raise ValueError ถ้ารูปแบบผิดหรือเป็นวันในอนาคต
    """
    text = text.strip()
    parsed = None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(text, fmt).date()
            break
        except ValueError:
            continue
    if parsed is None:
        raise ValueError("รูปแบบวันที่ไม่ถูกต้อง ใช้ YYYY-MM-DD หรือ DD/MM/YYYY")
    if parsed.year >= 2400:  # ปี พ.ศ.
        try:
            parsed = parsed.replace(year=parsed.year - 543)
        except ValueError:  # เช่น 29 ก.พ. ที่ปี ค.ศ. ไม่ใช่ปีอธิกสุรทิน
            raise ValueError("วันที่ไม่ถูกต้อง")
    if parsed > date.today():
        raise ValueError("วันเกิดต้องไม่เป็นวันในอนาคต")
    return parsed


def get_birth_apod(birthday: date) -> dict:
    """คืนข้อมูล APOD ของวันเกิด (ไม่ print จึงนำไปใช้กับเว็บ/GUI ได้)
    raise BeforeApodError ถ้าเกิดก่อน 1995-06-16
    raise NasaApiError ถ้า API มีปัญหา
    """
    if birthday < APOD_START:
        raise BeforeApodError(
            "ไม่มีข้อมูลภาพสำหรับวันเกิดนี้ "
            "NASA APOD เริ่มมีข้อมูลตั้งแต่วันที่ 16 มิถุนายน 1995"
        )
    return get_apod(birthday.isoformat())


def show_birth_apod(birthday: date) -> bool:
    """แสดงผลแบบ CLI คืน True ถ้าแสดงสำเร็จ"""
    try:
        apod = get_birth_apod(birthday)
    except NoDataError as e:  # รวม BeforeApodError
        print(f"⚠️  {e}")
        return False
    except NasaApiError as e:
        print(f"❌ {e}")
        return False

    print("\n=== ภาพดาราศาสตร์ประจำวันเกิดของคุณ ===")
    print(f"ชื่อภาพ     : {apod['title']}")
    print(f"วันที่เผยแพร่ : {apod['date']}")
    print(f"คำอธิบาย    : {_plain_text_explanation(apod['explanation'])}")
    print(f"บทความ APOD : {apod['url']}")
    if apod["media_type"] == "image":
        image_url = apod.get("hdurl")
        print(f"URL ภาพ     : {image_url or 'ไม่มี URL ภาพโดยตรง'}")
    elif apod["media_type"] == "video":
        video_url = apod.get("video_url")
        print(f"URL วิดีโอ  : {video_url or 'ไม่มี URL วิดีโอโดยตรง'}")
    else:
        print(f"(ชนิดสื่อ: {apod['media_type']})")
    return True


def run_birth_year() -> None:
    """Entry point สำหรับให้ CLI หลักเรียกใช้ฟีเจอร์ Birth Year."""
    run()


def run() -> None:
    """วนรับวันเกิดจนกว่าจะกรอกถูกหรือพิมพ์ q เพื่อออก"""
    while True:
        text = input("กรอกวันเกิด (YYYY-MM-DD หรือ DD/MM/YYYY, q = ออก): ")
        if text.strip().lower() == "q":
            return
        try:
            birthday = parse_birthday(text)
        except ValueError as e:
            print(f"⚠️  {e}")
            continue
        show_birth_apod(birthday)
        return


if __name__ == "__main__":
    run()