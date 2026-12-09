"""Deterministic unit tests for the NASA APOD API module."""

from unittest.mock import Mock

import pytest
import requests

from api import nasa_api


REQUEST_DATE = "2024-01-01"
EXPECTED_URL = f"{nasa_api.APOD_URL}/240101"


@pytest.fixture(autouse=True)
def clear_nasa_api_key(monkeypatch):
    monkeypatch.delenv("NASA_API_KEY", raising=False)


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
    assert result["video_url"] is None
    get_mock.assert_called_once_with(EXPECTED_URL, timeout=nasa_api.TIMEOUT)


@pytest.mark.parametrize(
    ("api_key", "expected_params"),
    [
        ("test-api-key", {"api_key": "test-api-key"}),
        (None, None),
        ("", None),
    ],
)
def test_get_apod_only_sends_nonempty_api_key(
    monkeypatch, api_key, expected_params
):
    mock_response(monkeypatch, payload=apod_payload())
    get_mock = nasa_api.requests.get
    if api_key is not None:
        monkeypatch.setenv("NASA_API_KEY", api_key)

    nasa_api.get_apod(REQUEST_DATE)

    if expected_params is None:
        get_mock.assert_called_once_with(EXPECTED_URL, timeout=nasa_api.TIMEOUT)
    else:
        get_mock.assert_called_once_with(
            EXPECTED_URL, params=expected_params, timeout=nasa_api.TIMEOUT
        )


@pytest.mark.parametrize(
    ("date_str", "date_code"),
    [
        ("2000-01-01", "000101"),
        ("1995-06-16", "950616"),
        ("2026-12-09", "261209"),
    ],
)
def test_get_apod_formats_single_date_path(monkeypatch, date_str, date_code):
    mock_response(monkeypatch, payload=apod_payload(date=date_str))
    get_mock = nasa_api.requests.get

    result = nasa_api.get_apod(date_str)

    assert result["date"] == date_str
    get_mock.assert_called_once_with(
        f"{nasa_api.APOD_URL}/{date_code}", timeout=nasa_api.TIMEOUT
    )


@pytest.mark.parametrize("date_str", ["2024-1-1", "2024-02-30", "not-a-date"])
def test_get_apod_rejects_invalid_date_without_request(monkeypatch, date_str):
    get_mock = Mock()
    monkeypatch.setattr(nasa_api.requests, "get", get_mock)

    with pytest.raises(nasa_api.NasaApiError, match="รูปแบบวันที่ไม่ถูกต้อง"):
        nasa_api.get_apod(date_str)

    get_mock.assert_not_called()


def test_get_apod_selects_requested_date_from_list_response(monkeypatch):
    other_day = apod_payload(date="2023-12-31", title="Previous APOD")
    requested_day = apod_payload(title="Requested APOD")
    mock_response(monkeypatch, payload=[other_day, requested_day])

    result = nasa_api.get_apod(REQUEST_DATE)

    assert result["date"] == REQUEST_DATE
    assert result["title"] == "Requested APOD"


def test_get_apod_extracts_video_url_from_basic_html(monkeypatch):
    payload = apod_payload(
        media_type="video",
        basic_html='<iframe src="https://youtube.com/embed/sample"></iframe>',
    )
    mock_response(monkeypatch, payload=payload)

    result = nasa_api.get_apod(REQUEST_DATE)

    assert result["url"] == payload["url"]
    assert result["video_url"] == "https://youtube.com/embed/sample"


@pytest.mark.parametrize("status_code", [400, 404])
def test_get_apod_raises_no_data_error_for_http_400_and_404(
    monkeypatch, status_code
):
    mock_response(monkeypatch, status_code=status_code)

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
