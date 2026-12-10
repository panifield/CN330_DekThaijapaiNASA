import re
import shutil
import textwrap
from datetime import date, datetime
from html.parser import HTMLParser

from api.nasa_api import APOD_START_DATE, NasaApiError, NoDataError, get_apod

APOD_START = datetime.strptime(APOD_START_DATE, "%Y-%m-%d").date()


class _ExplanationParser(HTMLParser):
    """Extract readable explanation text and preserve hyperlink destinations."""

    _BLOCK_TAGS = {
        "address", "article", "blockquote", "dd", "div", "dl", "dt",
        "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2",
        "h3", "h4", "h5", "h6", "header", "li", "main", "nav", "ol", "p",
        "pre", "section", "table", "tbody", "td", "th", "thead", "tr", "ul",
    }
    _PARAGRAPH_BREAK = "\x01"
    _LINE_BREAK = "\x02"
    _INLINE_BOUNDARY = "\x03"

    def __init__(self) -> None:
        super().__init__()
        self.parts = []
        self._anchors = []
        self.links = []

    def handle_starttag(self, tag, attrs) -> None:
        if tag in self._BLOCK_TAGS:
            self.parts.append(self._PARAGRAPH_BREAK)
        elif tag in ("br", "hr"):
            self.parts.append(self._LINE_BREAK)
        else:
            self.parts.append(self._INLINE_BOUNDARY)
            if tag == "a":
                self._anchors.append((len(self.parts), dict(attrs).get("href")))
            elif tag == "img":
                alt = dict(attrs).get("alt")
                if alt:
                    self.parts.append(alt)

    def handle_startendtag(self, tag, attrs) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in ("br", "hr", "img"):
            self.handle_endtag(tag)

    def handle_endtag(self, tag) -> None:
        if tag in self._BLOCK_TAGS:
            self.parts.append(self._PARAGRAPH_BREAK)
        elif tag in ("br", "hr"):
            self.parts.append(self._LINE_BREAK)
        else:
            if tag == "a" and self._anchors:
                start, href = self._anchors.pop()
                link_text = "".join(self.parts[start:])
                for marker in (
                    self._INLINE_BOUNDARY,
                    self._PARAGRAPH_BREAK,
                    self._LINE_BREAK,
                ):
                    link_text = link_text.replace(marker, " ")
                link_text = " ".join(link_text.split())
                if href is not None:
                    self.links.append((link_text or "Unlabeled link", href))
            self.parts.append(self._INLINE_BOUNDARY)

    def handle_data(self, data) -> None:
        self.parts.append(data)


def _explanation_text_and_links(
    explanation: str,
) -> tuple[str, list[tuple[str, str]]]:
    parser = _ExplanationParser()
    parser.feed(explanation)
    parser.close()
    text = "".join(parser.parts).replace(
        _ExplanationParser._INLINE_BOUNDARY, " "
    )
    text = re.sub(r"[ \t\r\n\f\v]+", " ", text)
    text = text.replace(_ExplanationParser._PARAGRAPH_BREAK, "\n\n")
    text = text.replace(_ExplanationParser._LINE_BREAK, "\n")

    lines = []
    for line in text.splitlines():
        line = " ".join(line.split())
        line = re.sub(r"\s+([,.;:!?%)\]])", r"\1", line)
        line = re.sub(r"([\[(])\s+", r"\1", line)
        if line or (lines and lines[-1]):
            lines.append(line)
    return "\n".join(lines).strip(), parser.links


def _plain_text_explanation(explanation: str) -> str:
    return _explanation_text_and_links(explanation)[0]


def _terminal_width() -> int:
    return max(40, shutil.get_terminal_size(fallback=(88, 24)).columns)


def _print_labeled_value(label: str, value: str, width: int) -> None:
    prefix = f"  {label:<20}: "
    print(textwrap.fill(
        str(value),
        width=width,
        initial_indent=prefix,
        subsequent_indent=" " * len(prefix),
        break_long_words=False,
        break_on_hyphens=False,
    ))


def _print_explanation(explanation: str, width: int) -> None:
    for paragraph in explanation.split("\n"):
        if paragraph:
            print(textwrap.fill(
                paragraph,
                width=width,
                initial_indent="  ",
                subsequent_indent="  ",
                break_long_words=False,
                break_on_hyphens=False,
            ))
        else:
            print()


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

    width = _terminal_width()
    separator = "=" * min(width, 72)
    section_separator = "-" * min(width, 72)
    media_type = apod.get("media_type")
    image_url = None if media_type == "video" else apod.get("hdurl")
    video_url = apod.get("video_url")

    print(f"\n{separator}")
    print("YOUR BIRTHDAY IN SPACE")
    _print_labeled_value("Image title", apod["title"], width)
    _print_labeled_value("Publication date", apod["date"], width)
    print(separator)

    print("\nASTRONOMY IMAGE")
    if image_url:
        _print_labeled_value("Direct image URL", image_url, width)
    else:
        print("  No direct image available.")

    print(f"\n{section_separator}")
    print("THE STORY BEHIND THE IMAGE")
    explanation, references = _explanation_text_and_links(apod["explanation"])
    _print_explanation(explanation, width)

    print(f"\n{section_separator}")
    print("REFERENCES & LINKS")
    if references:
        for index, (label, url) in enumerate(references, start=1):
            reference = f"{index}. {label} — {url}"
            print(textwrap.fill(
                reference,
                width=width,
                initial_indent="  ",
                subsequent_indent="     ",
                break_long_words=False,
                break_on_hyphens=False,
            ))
    else:
        print("  No references or links in the explanation.")

    print(f"\n{section_separator}")
    print("IMAGE INFORMATION")
    _print_labeled_value("Image title", apod["title"], width)
    _print_labeled_value("Publication date", apod["date"], width)
    if media_type:
        _print_labeled_value("Media type", media_type, width)
    credit = apod.get("credit")
    if credit:
        _print_labeled_value("Credit", credit, width)

    print(f"\n{section_separator}")
    print("IMAGE RESOURCES")
    _print_labeled_value("NASA APOD article", apod.get("url") or "Not available", width)
    _print_labeled_value(
        "Direct image URL", image_url or "No direct image available.", width
    )
    if video_url:
        _print_labeled_value("Video URL", video_url, width)

    print(f"\n{section_separator}")
    print("SOURCE")
    print("  NASA Astronomy Picture of the Day (APOD)")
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