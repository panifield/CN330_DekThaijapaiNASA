"""Deterministic unit tests for the NASA APOD API module."""

from unittest.mock import Mock

import pytest
import requests

from api import nasa_api


REQUEST_DATE = "2024-01-01"
EXPECTED_URL = f"{nasa_api.APOD_URL}/240101"


def apod_payload(**overrides):
    """Return a complete API payload, optionally replacing selected fields."""
    payload = {
        "date": REQUEST_DATE,
        "title": "Aurora over the Mountains",
        "explanation": "A sample APOD explanation.",
        "media_type": "image",
        "url": "https://science.nasa.gov/image-article/sample-apod/",
        "hdurl": "https://assets.science.nasa.gov/apod/sample.jpg",
    }
    payload.update(overrides)
    return payload


def mock_response(monkeypatch, status_code=200, payload=None):
    """Patch the exact requests.get reference used inside nasa_api."""
    response = Mock()
    response.status_code = status_code
    response.ok = 200 <= status_code < 400
    if payload is not None:
        response.json.return_value = payload
    monkeypatch.setattr(nasa_api.requests, "get", Mock(return_value=response))
    return response


def test_get_apod_returns_normalized_fields_and_uses_date_path(monkeypatch):
    payload = apod_payload()
    mock_response(monkeypatch, payload=payload)
    get_mock = nasa_api.requests.get

    result = nasa_api.get_apod(REQUEST_DATE)

    assert result["title"] == payload["title"]
    assert result["date"] == REQUEST_DATE
    assert result["explanation"] == payload["explanation"]
    assert result["url"] == payload["url"]
    assert result["hdurl"] == payload["hdurl"]
    assert result["media_type"] == payload["media_type"]
    get_mock.assert_called_once_with(EXPECTED_URL, timeout=nasa_api.TIMEOUT)


def test_get_apod_selects_requested_date_from_list_response(monkeypatch):
    other_day = apod_payload(date="2023-12-31", title="Previous APOD")
    requested_day = apod_payload(title="Requested APOD")
    mock_response(monkeypatch, payload=[other_day, requested_day])

    result = nasa_api.get_apod(REQUEST_DATE)

    assert result["date"] == REQUEST_DATE
    assert result["title"] == "Requested APOD"


def test_get_apod_raises_no_data_error_for_http_404(monkeypatch):
    mock_response(monkeypatch, status_code=404)

    with pytest.raises(nasa_api.NoDataError, match="ไม่พบข้อมูล APOD"):
        nasa_api.get_apod(REQUEST_DATE)


def test_get_apod_raises_api_error_for_http_429(monkeypatch):
    mock_response(monkeypatch, status_code=429)

    with pytest.raises(nasa_api.NasaApiError, match="เกินจำนวนที่กำหนด"):
        nasa_api.get_apod(REQUEST_DATE)


@pytest.mark.parametrize("status_code", [500, 503])
def test_get_apod_raises_api_error_for_server_errors(monkeypatch, status_code):
    mock_response(monkeypatch, status_code=status_code)

    with pytest.raises(nasa_api.NasaApiError, match=f"HTTP {status_code}"):
        nasa_api.get_apod(REQUEST_DATE)


def test_get_apod_raises_api_error_on_timeout(monkeypatch):
    get_mock = Mock(side_effect=requests.exceptions.Timeout)
    monkeypatch.setattr(nasa_api.requests, "get", get_mock)

    with pytest.raises(nasa_api.NasaApiError, match="timeout"):
        nasa_api.get_apod(REQUEST_DATE)


def test_get_apod_raises_api_error_on_connection_error(monkeypatch):
    get_mock = Mock(side_effect=requests.exceptions.ConnectionError)
    monkeypatch.setattr(nasa_api.requests, "get", get_mock)

    with pytest.raises(nasa_api.NasaApiError, match="เชื่อมต่อ"):
        nasa_api.get_apod(REQUEST_DATE)


def test_get_apod_raises_api_error_for_invalid_json(monkeypatch):
    response = mock_response(monkeypatch)
    response.json.side_effect = ValueError("not valid JSON")

    with pytest.raises(nasa_api.NasaApiError, match="JSON ที่อ่านไม่ได้"):
        nasa_api.get_apod(REQUEST_DATE)


@pytest.mark.parametrize("missing_field", [
    "date",
    "title",
    "explanation",
    "media_type",
    "url",
])
def test_get_apod_raises_api_error_for_missing_required_field(
    monkeypatch, missing_field
):
    payload = apod_payload()
    payload.pop(missing_field)
    mock_response(monkeypatch, payload=payload)

    with pytest.raises(nasa_api.NasaApiError, match="ขาดข้อมูลที่จำเป็น"):
        nasa_api.get_apod(REQUEST_DATE)


def test_get_apod_raises_api_error_when_response_date_does_not_match(monkeypatch):
    mock_response(monkeypatch, payload=apod_payload(date="2023-12-31"))

    with pytest.raises(nasa_api.NasaApiError, match="ไม่ตรงกับวันที่ร้องขอ"):
        nasa_api.get_apod(REQUEST_DATE)
