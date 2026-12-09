
import requests
from datetime import date

BASE_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"
APOD_START_DATE = date(1995, 6, 16)
TIMEOUT = 10


class NasaApiError(Exception):
    """ข้อผิดพลาดทั่วไปจาก NASA API"""


class NoDataError(NasaApiError):
    """ไม่มีข้อมูลในวันที่ที่ขอ"""


def get_apod(date_str: str) -> dict:
    """ดึง APOD ตามวันที่ YYYY-MM-DD คืน dict ที่จัดรูปแล้ว"""

    try:
        requested_date = date.fromisoformat(date_str)
    except ValueError:
        raise NasaApiError("รูปแบบวันที่ไม่ถูกต้อง (YYYY-MM-DD)")

    if requested_date < APOD_START_DATE:
        raise NoDataError("NASA APOD เริ่มเผยแพร่ตั้งแต่ 1995-06-16")

    date_code = requested_date.strftime("%y%m%d")
    url = f"{BASE_URL}/{date_code}"

    try:
        resp = requests.get(url, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise NasaApiError("NASA API ไม่ตอบสนอง (timeout)")
    except requests.exceptions.RequestException:
        raise NasaApiError("เชื่อมต่อ NASA API ไม่ได้")

    if resp.status_code == 404:
        raise NoDataError("ไม่มีข้อมูลภาพสำหรับวันที่นี้")

    if not resp.ok:
        raise NasaApiError(f"NASA API ผิดพลาด ({resp.status_code})")

    try:
        data = resp.json()
    except ValueError:
        raise NasaApiError("NASA API ส่งข้อมูลที่อ่านไม่ได้")

    if not isinstance(data, dict):
        raise NasaApiError("รูปแบบข้อมูล NASA API ไม่ถูกต้อง")

    media_type = data.get("media_type", "image")

    image_url = data.get("hdurl") if media_type == "image" else None

    return {
        "title": data.get("title", "-"),
        "date": data.get("date", date_str),
        "explanation": data.get("explanation", "-"),
        "url": image_url or data.get("url") or "-",
        "media_type": media_type,
        "video_url": data.get("url") if media_type == "video" else None,
    }
from datetime import datetime

import requests


APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"
APOD_START_DATE = "1995-06-16"
TIMEOUT = 10


class NasaApiError(Exception):
    """ข้อผิดพลาดทั่วไปจาก NASA APOD API"""


class NoDataError(NasaApiError):
    """ไม่มีข้อมูล APOD สำหรับวันที่ร้องขอ"""


def get_apod(date_str: str) -> dict:
    """ดึง APOD ตามวันที่ YYYY-MM-DD และคืนเฉพาะข้อมูลที่โปรเจกต์ใช้

    Endpoint ใหม่รับวันที่ใน path เป็นรูปแบบ YYMMDD และคืนข้อมูลเป็น object
    (บางกรณีอาจเป็น list) โดย url เป็นหน้า APOD ส่วน hdurl เป็น URL ภาพเมื่อมี
    """
    try:
        requested_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except (TypeError, ValueError) as exc:
        raise ValueError("วันที่ต้องอยู่ในรูปแบบ YYYY-MM-DD") from exc

    if requested_date.strftime("%Y-%m-%d") != date_str:
        raise ValueError("วันที่ต้องอยู่ในรูปแบบ YYYY-MM-DD")
    if requested_date.isoformat() < APOD_START_DATE:
        raise NoDataError(f"APOD ไม่มีข้อมูลก่อนวันที่ {APOD_START_DATE}")

    date_code = requested_date.strftime("%y%m%d")
    request_url = f"{APOD_URL}/{date_code}"
    try:
        response = requests.get(request_url, timeout=TIMEOUT)
    except requests.exceptions.Timeout as exc:
        raise NasaApiError("NASA APOD ไม่ตอบสนอง (timeout)") from exc
    except requests.exceptions.RequestException as exc:
        raise NasaApiError("เชื่อมต่อ NASA APOD ไม่ได้") from exc

    if response.status_code in (400, 404):
        raise NoDataError(f"ไม่พบข้อมูล APOD สำหรับวันที่ {date_str}")
    if response.status_code == 429:
        raise NasaApiError("เรียก NASA APOD เกินจำนวนที่กำหนด กรุณาลองใหม่ภายหลัง")
    if not response.ok:
        raise NasaApiError(f"NASA APOD ผิดพลาด (HTTP {response.status_code})")

    try:
        payload = response.json()
    except ValueError as exc:
        raise NasaApiError("NASA APOD ส่ง JSON ที่อ่านไม่ได้") from exc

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
            f"วันที่ใน response ({data['date']!r}) ไม่ตรงกับวันที่ร้องขอ ({date_str})"
        )

    return {
        "date": data["date"],
        "title": data["title"],
        "explanation": data["explanation"],
        "media_type": data["media_type"],
        # url remains the APOD article URL for compatibility; use hdurl for the image.
        "url": data["url"],
        "hdurl": data.get("hdurl") or None,
    }
