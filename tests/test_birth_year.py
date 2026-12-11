from datetime import date

import pytest

from api.nasa_api import NasaApiError, NoDataError
from features import birth_year


def apod_result(**overrides):
    result = {
        "date": "2000-01-02",
        "title": "A Sample APOD",
        "explanation": "A sample explanation.",
        "media_type": "image",
        "url": "https://science.nasa.gov/apod/sample/",
        "hdurl": "https://images.nasa.gov/sample.jpg",
        "video_url": None,
    }
    result.update(overrides)
    return result


def test_show_birth_apod_prints_article_and_direct_image_urls(monkeypatch, capsys):
    monkeypatch.setattr(
        birth_year, "get_birth_apod", lambda birthday: apod_result()
    )

    assert birth_year.show_birth_apod(date(2000, 1, 2)) is True

    output = capsys.readouterr().out
    assert "A Sample APOD" in output
    assert "2000-01-02" in output
    assert "A sample explanation." in output
    assert "NASA APOD article   : https://science.nasa.gov/apod/sample/" in output
    assert "Direct image URL    : https://images.nasa.gov/sample.jpg" in output
    assert "Direct image URL    : https://science.nasa.gov/apod/sample/" not in output


def test_show_birth_apod_strips_html_from_explanation(monkeypatch, capsys):
    explanation = (
        "<p>A <strong>small asteroid</strong> passed "
        '<a href="https://example.com">near Earth</a>.</p>'
        "<p>  It was   observed <em>carefully</em>. </p>"
    )
    monkeypatch.setattr(
        birth_year,
        "get_birth_apod",
        lambda birthday: apod_result(explanation=explanation),
    )

    assert birth_year.show_birth_apod(date(2000, 1, 2)) is True

    output = capsys.readouterr().out
    assert "small asteroid" in output
    assert "near Earth" in output
    assert "observed carefully." in output
    assert "<strong>" not in output
    assert "<a href=" not in output
    story = output.split("THE STORY BEHIND THE IMAGE", 1)[1].split(
        "REFERENCES & LINKS", 1
    )[0]
    assert "https://example.com" not in story
    assert "1. near Earth — https://example.com" in output


def test_show_birth_apod_preserves_plain_text_explanation(monkeypatch, capsys):
    monkeypatch.setattr(
        birth_year,
        "get_birth_apod",
        lambda birthday: apod_result(
            explanation="A plain-text asteroid explanation."
        ),
    )

    assert birth_year.show_birth_apod(date(2000, 1, 2)) is True

    output = capsys.readouterr().out
    assert "A plain-text asteroid explanation." in output
    assert "<" not in output


def test_show_birth_apod_prints_video_url_separately(monkeypatch, capsys):
    monkeypatch.setattr(
        birth_year,
        "get_birth_apod",
        lambda birthday: apod_result(
            media_type="video",
            video_url="https://youtube.com/watch?v=sample",
        ),
    )

    assert birth_year.show_birth_apod(date(2000, 1, 2)) is True

    output = capsys.readouterr().out
    assert "NASA APOD article   : https://science.nasa.gov/apod/sample/" in output
    assert "Video URL           : https://youtube.com/watch?v=sample" in output
    assert "https://images.nasa.gov/sample.jpg" not in output


def test_show_birth_apod_does_not_use_article_as_missing_image_url(
    monkeypatch, capsys
):
    monkeypatch.setattr(
        birth_year, "get_birth_apod", lambda birthday: apod_result(hdurl=None)
    )

    assert birth_year.show_birth_apod(date(2000, 1, 2)) is True

    output = capsys.readouterr().out
    assert "No direct image available." in output
    assert "NASA APOD article   : https://science.nasa.gov/apod/sample/" in output


@pytest.mark.parametrize(
    "error",
    [
        NoDataError("No APOD for this date"),
        NasaApiError("NASA API unavailable"),
    ],
)
def test_show_birth_apod_handles_api_errors(monkeypatch, capsys, error):
    def raise_error(birthday):
        raise error

    monkeypatch.setattr(birth_year, "get_birth_apod", raise_error)

    assert birth_year.show_birth_apod(date(2000, 1, 2)) is False
    assert str(error) in capsys.readouterr().out


def test_run_handles_invalid_input_without_calling_api(monkeypatch, capsys):
    inputs = iter(["not a date", "q"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(inputs))
    api_called = False

    def fail_if_called(birthday):
        nonlocal api_called
        api_called = True

    monkeypatch.setattr(birth_year, "show_birth_apod", fail_if_called)

    birth_year.run()

    assert "รูปแบบวันที่ไม่ถูกต้อง" in capsys.readouterr().out
    assert api_called is False


def test_run_birth_year_delegates_to_run(monkeypatch):
    called = False

    def fake_run():
        nonlocal called
        called = True

    monkeypatch.setattr(birth_year, "run", fake_run)

    birth_year.run_birth_year()

    assert called is True
