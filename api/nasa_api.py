import os
from datetime import datetime
from html.parser import HTMLParser

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"
APOD_URL = BASE_URL
APOD_START_DATE = "1995-06-16"
TIMEOUT = 30


class NasaApiError(Exception):
    """ข้อผิดพลาดทั่วไปจาก NASA API"""


class NoDataError(NasaApiError):
    """ไม่มีข้อมูลในวันที่ที่ขอ"""


class _VideoUrlParser(HTMLParser):
    """Collect video source and embedded player URLs from APOD HTML."""

    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag in ("source", "video", "iframe"):
            url = dict(attrs).get("src")
            if url:
                self.urls.append(url)


def _extract_video_url(basic_html):
    if not isinstance(basic_html, str) or not basic_html:
        return None
    parser = _VideoUrlParser()
    parser.feed(basic_html)
    return parser.urls[0] if parser.urls else None


def get_apod(date_str: str) -> dict:
    """ดึง APOD ตามวันที่ YYYY-MM-DD และคืนข้อมูลในรูปแบบที่โปรเจกต์ใช้"""
    try:
        requested_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except (TypeError, ValueError) as exc:
        raise NasaApiError("รูปแบบวันที่ไม่ถูกต้อง (YYYY-MM-DD)") from exc

    if requested_date.strftime("%Y-%m-%d") != date_str:
        raise NasaApiError("รูปแบบวันที่ไม่ถูกต้อง (YYYY-MM-DD)")
    if requested_date.isoformat() < APOD_START_DATE:
        raise NoDataError(f"ไม่มีข้อมูล APOD ก่อนวันที่ {APOD_START_DATE}")

    request_url = f"{APOD_URL}/{requested_date.strftime('%y%m%d')}"
    try:
        request_options = {"timeout": TIMEOUT}
        api_key = os.getenv("NASA_API_KEY", "").strip()
        if api_key:
            request_options["params"] = {"api_key": api_key}
        resp = requests.get(request_url, **request_options)
    except requests.exceptions.Timeout as exc:
        raise NasaApiError("NASA API ไม่ตอบสนอง (timeout)") from exc
    except requests.exceptions.RequestException as exc:
        raise NasaApiError("เชื่อมต่อ NASA API ไม่ได้") from exc

    if resp.status_code in (400, 404):
        raise NoDataError(f"ไม่พบข้อมูล APOD สำหรับวันที่ {date_str}")
    if resp.status_code == 429:
        raise NasaApiError("เรียก API เกินจำนวนที่กำหนด กรุณาลองใหม่ภายหลัง")
    if not resp.ok:
        raise NasaApiError(f"NASA API ผิดพลาด (HTTP {resp.status_code})")

    try:
        payload = resp.json()
    except ValueError as exc:
        raise NasaApiError("NASA API ส่ง JSON ที่อ่านไม่ได้") from exc

    if isinstance(payload, list):
        matches = [
            item for item in payload
            if isinstance(item, dict) and item.get("date") == date_str
        ]
        if not matches:
            raise NoDataError(f"ไม่พบข้อมูล APOD สำหรับวันที่ {date_str}")
        data = matches[0]
    elif isinstance(payload, dict):
        data = payload
    else:
        raise NasaApiError("NASA APOD ส่ง JSON ในรูปแบบที่ไม่รองรับ")

    required_fields = ("date", "title", "explanation", "media_type", "url")
    missing_fields = [
        field for field in required_fields
        if field not in data or data[field] is None or data[field] == ""
    ]
    if missing_fields:
        raise NasaApiError(
            "NASA APOD ขาดข้อมูลที่จำเป็น: " + ", ".join(missing_fields)
        )
    if data["date"] != date_str:
        raise NasaApiError(
            f"วันที่ใน response ({data['date']!r}) "
            f"ไม่ตรงกับวันที่ร้องขอ ({date_str})"
        )

    video_url = data.get("video_url")
    if not video_url and data["media_type"] in ("video", "iframe"):
        video_url = _extract_video_url(data.get("basic_html"))

    return {
        "date": data["date"],
        "title": data["title"],
        "explanation": data["explanation"],
        "media_type": data["media_type"],
        "url": data["url"],
        "hdurl": data.get("hdurl") or None,
        "video_url": video_url,
    }