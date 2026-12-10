"""ตัวเรียก NASA Image and Video Library API สำหรับ Cosmic Twin."""

from __future__ import annotations

from dataclasses import dataclass

import requests


NASA_IMAGE_SEARCH_URL = "https://images-api.nasa.gov/search"
REQUEST_TIMEOUT_SECONDS = 10


class NasaImageError(Exception):
    """เรียกหรืออ่านข้อมูลจาก NASA Image Library ไม่สำเร็จ."""


@dataclass(frozen=True)
class NasaImage:
    """ข้อมูลภาพหนึ่งรายการที่แสดงใน CLI ได้."""

    nasa_id: str
    title: str
    description: str
    preview_url: str | None

    @property
    def page_url(self) -> str:
        return f"https://images.nasa.gov/details/{self.nasa_id}"


def _first_image(payload: dict) -> NasaImage | None:
    """แปลง JSON ผลการค้นหาเป็นภาพแรก หรือ None หากไม่พบผลลัพธ์."""
    items = payload.get("collection", {}).get("items", [])
    if not items:
        return None

    item = items[0]
    data = (item.get("data") or [{}])[0]
    nasa_id = data.get("nasa_id")
    title = data.get("title")
    if not nasa_id or not title:
        raise NasaImageError("ข้อมูลภาพจาก NASA ไม่ครบถ้วน")

    links = item.get("links") or []
    preview_url = next((link.get("href") for link in links if link.get("href")), None)
    description = " ".join((data.get("description") or "ไม่มีคำอธิบายจาก NASA").split())
    return NasaImage(nasa_id=nasa_id, title=title, description=description, preview_url=preview_url)


def search_planet_image(planet_name: str) -> NasaImage | None:
    """ค้นหาภาพ NASA ภาพแรกของดาวที่ระบุ โดยไม่ต้องใช้ API key.

    Raises:
        NasaImageError: เมื่อเชื่อมต่อไม่ได้, API ตอบ error หรือ JSON ไม่ถูกต้อง
    """
    try:
        response = requests.get(
            NASA_IMAGE_SEARCH_URL,
            params={"q": planet_name, "media_type": "image", "page_size": 1},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as error:
        raise NasaImageError(f"เชื่อมต่อ NASA Image Library ไม่ได้ ({error.__class__.__name__})") from error
    except ValueError as error:
        raise NasaImageError("ข้อมูลที่ได้จาก NASA Image Library ไม่ใช่ JSON") from error

    return _first_image(payload)
