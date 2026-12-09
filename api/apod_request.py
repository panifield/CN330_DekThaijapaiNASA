
"""Minimal NASA APOD request example for Step 2."""

from datetime import datetime
import json

import requests

APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"
APOD_DATE = "2000-01-01"
TIMEOUT_SECONDS = 10

requested_date = datetime.strptime(APOD_DATE, "%Y-%m-%d").date()
request_url = f"{APOD_URL}/{requested_date.strftime('%y%m%d')}"

try:
    response = requests.get(request_url, timeout=TIMEOUT_SECONDS)
except requests.exceptions.Timeout as exc:
    print("Request failed: timeout")
    raise SystemExit(1) from exc
except requests.exceptions.RequestException as exc:
    print(f"Request failed: {exc}")
    raise SystemExit(1) from exc

print(f"HTTP status: {response.status_code}")

try:
    data = response.json()
except ValueError:
    print("Response is not valid JSON:")
    print(response.text)
    raise SystemExit(1)

print("JSON response:")
print(json.dumps(data, indent=2))

if not response.ok:
    print("Request failed:", response.status_code)
    raise SystemExit(1)

# Normalize response to a list of records.
if isinstance(data, dict):
    records = [data]
elif isinstance(data, list):
    records = data
else:
    print(f"Unexpected JSON response type: {type(data)}")
    raise SystemExit(1)

# Find the requested Birth Year date.
record = next(
    (
        item for item in records
        if isinstance(item, dict) and item.get("date") == APOD_DATE
    ),
    None,
)

if record is None:
    print(f"No APOD record found for {APOD_DATE}")
    print("Returned dates:")
    for item in records:
        if isinstance(item, dict):
            print(item.get("date"))
    raise SystemExit(1)

required_fields = ("title", "date", "explanation", "media_type")
missing_fields = [
    field for field in required_fields
    if not record.get(field)
]

print("\nBirth Year validation:")
print("Missing fields:", missing_fields)
print("Requested date matched:", record["date"] == APOD_DATE)
print("Title:", record.get("title"))
print("Date:", record.get("date"))
print("Media type:", record.get("media_type"))
print("Article URL:", record.get("url"))
print("Image URL:", record.get("hdurl"))

if record.get("media_type") != "image":
    print("Warning: This APOD is not an image.")
