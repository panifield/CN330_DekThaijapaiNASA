"""NASA NeoWs client for Cosmic Twin. Every request sends NASA_API_KEY."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date

import requests
from dotenv import load_dotenv

NEOWS_FEED_URL = "https://api.nasa.gov/neo/rest/v1/feed"
REQUEST_TIMEOUT_SECONDS = 10


class NasaNeoWsError(Exception):
    """NASA NeoWs cannot be reached or its response cannot be read."""


class MissingNasaApiKeyError(NasaNeoWsError):
    """NASA_API_KEY is absent."""


@dataclass(frozen=True)
class NearEarthObject:
    name: str
    close_approach_date: str
    miss_distance_km: float
    diameter_max_m: float
    is_potentially_hazardous: bool


def _parse_asteroid(item: dict, expected_date: str) -> NearEarthObject | None:
    approaches = item.get("close_approach_data") or []
    approach = next((row for row in approaches if row.get("close_approach_date") == expected_date), None)
    try:
        return NearEarthObject(
            name=item["name"],
            close_approach_date=approach["close_approach_date"],
            miss_distance_km=float(approach["miss_distance"]["kilometers"]),
            diameter_max_m=float(item["estimated_diameter"]["meters"]["estimated_diameter_max"]),
            is_potentially_hazardous=bool(item["is_potentially_hazardous_asteroid"]),
        )
    except (KeyError, TypeError, ValueError):
        return None


def fetch_near_earth_objects(
    on_date: date | None = None, api_key: str | None = None
) -> list[NearEarthObject]:
    """Fetch all NEOs approaching Earth today from NeoWs using NASA_API_KEY."""
    load_dotenv()
    on_date = on_date or date.today()
    api_key = api_key or os.getenv("NASA_API_KEY", "").strip()
    if not api_key:
        raise MissingNasaApiKeyError("ไม่พบ NASA_API_KEY ในไฟล์ .env")

    date_text = on_date.isoformat()
    try:
        response = requests.get(
            NEOWS_FEED_URL,
            params={"start_date": date_text, "end_date": date_text, "api_key": api_key},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as error:
        raise NasaNeoWsError(f"เชื่อมต่อ NASA NeoWs ไม่ได้ ({error.__class__.__name__})") from error
    except ValueError as error:
        raise NasaNeoWsError("ข้อมูลที่ได้จาก NASA NeoWs ไม่ใช่ JSON") from error

    rows = payload.get("near_earth_objects", {}).get(date_text, [])
    if not isinstance(rows, list):
        raise NasaNeoWsError("ข้อมูล NeoWs ไม่มีรายการวัตถุใกล้โลก")
    objects = [item for row in rows if (item := _parse_asteroid(row, date_text)) is not None]
    return sorted(objects, key=lambda item: item.miss_distance_km)
