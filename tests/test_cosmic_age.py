"""Tests for features.cosmic_age — รันด้วย: python -m unittest discover tests"""

import unittest
from datetime import date
from unittest.mock import patch

from api.jpl_horizons import PlanetData
from features.cosmic_age import (
    FALLBACK_ORBITAL_PERIODS,
    PlanetInfo,
    _display_width,
    calculate_planet_ages,
    days_until_next_birthday,
    earth_days_since,
    format_age_table,
    load_planet_info,
    parse_birth_date,
    split_planet_age,
)

TODAY = date(2026, 12, 9)
PERIODS = FALLBACK_ORBITAL_PERIODS


def make_info(distances=None):
    distances = distances or {planet: None for planet in PERIODS}
    return PlanetInfo(periods=dict(PERIODS), distances_km=distances)


class ParseBirthDateTests(unittest.TestCase):
    def test_valid_date(self):
        self.assertEqual(parse_birth_date("2004-05-12", TODAY), date(2004, 5, 12))

    def test_strips_whitespace_and_accepts_single_digits(self):
        self.assertEqual(parse_birth_date("  2004-5-2 ", TODAY), date(2004, 5, 2))

    def test_leap_day_valid(self):
        self.assertEqual(parse_birth_date("2004-02-29", TODAY), date(2004, 2, 29))

    def test_leap_day_invalid_in_non_leap_year(self):
        with self.assertRaisesRegex(ValueError, "อยู่จริง"):
            parse_birth_date("2023-02-29", TODAY)

    def test_nonexistent_date(self):
        with self.assertRaisesRegex(ValueError, "อยู่จริง"):
            parse_birth_date("2023-02-30", TODAY)

    def test_wrong_format(self):
        for text in ("abc", "", "12/05/2004", "2004/05/12", "20040512"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "รูปแบบ"):
                parse_birth_date(text, TODAY)

    def test_future_date(self):
        with self.assertRaisesRegex(ValueError, "อนาคต"):
            parse_birth_date("2026-12-10", TODAY)

    def test_today_is_allowed(self):
        self.assertEqual(parse_birth_date("2026-12-09", TODAY), TODAY)

    def test_too_old(self):
        with self.assertRaisesRegex(ValueError, "เก่าเกิน"):
            parse_birth_date("1800-01-01", TODAY)

    def test_buddhist_year_is_converted(self):
        # TODAY = 2026-12-09 = พ.ศ. 2569-12-09
        cases = {
            "2547-05-12": date(2004, 5, 12),
            "2547-02-29": date(2004, 2, 29),  # 2004 เป็นปีอธิกสุรทิน
            "2569-12-09": TODAY,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_birth_date(text, TODAY), expected)

    def test_buddhist_year_validation(self):
        cases = {
            "2546-02-29": "อยู่จริง",  # 2003 ไม่ใช่ปีอธิกสุรทิน
            "2569-12-10": "อนาคต",
            "2400-01-01": "เก่าเกิน",  # = ค.ศ. 1857
            "2399-01-01": "อนาคต",  # ต่ำกว่า 2400 ยังถือเป็น ค.ศ.
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, message):
                parse_birth_date(text, TODAY)


class AgeCalculationTests(unittest.TestCase):
    def test_earth_days(self):
        self.assertEqual(earth_days_since(date(2026, 12, 1), TODAY), 8)

    def test_has_all_eight_planets(self):
        self.assertEqual(len(calculate_planet_ages(1000, PERIODS)), 8)

    def test_earth_age_matches_calendar_years(self):
        days = earth_days_since(date(2004, 12, 9), TODAY)
        self.assertAlmostEqual(calculate_planet_ages(days, PERIODS)["Earth"], 22.0, delta=0.01)

    def test_inner_planets_give_older_ages(self):
        ages = calculate_planet_ages(8000, PERIODS)
        self.assertGreater(ages["Mercury"], ages["Earth"])
        self.assertGreater(ages["Earth"], ages["Neptune"])

    def test_zero_days(self):
        self.assertTrue(all(age == 0 for age in calculate_planet_ages(0, PERIODS).values()))

    def test_days_until_next_birthday(self):
        period = PERIODS["Mercury"]
        self.assertEqual(days_until_next_birthday(0, period), round(period))
        self.assertEqual(days_until_next_birthday(80, period), round(period - 80))


class SplitPlanetAgeTests(unittest.TestCase):
    def test_mercury_years_and_days(self):
        self.assertEqual(split_planet_age(100, PERIODS["Mercury"]), (1, 12))

    def test_zero_days(self):
        self.assertEqual(split_planet_age(0, PERIODS["Earth"]), (0, 0))

    def test_less_than_one_orbit(self):
        self.assertEqual(split_planet_age(8246, PERIODS["Neptune"]), (0, 8246))

    def test_parts_add_up_for_every_planet(self):
        days = 8246
        for planet, period in PERIODS.items():
            with self.subTest(planet=planet):
                years, remaining = split_planet_age(days, period)
                self.assertLess(remaining, period)
                self.assertLessEqual(years * period + remaining, days)
                self.assertGreater(years * period + remaining + 1, days)


class LoadPlanetInfoTests(unittest.TestCase):
    @patch("features.cosmic_age.fetch_all_planets")
    def test_uses_api_data(self, fetch):
        fetch.return_value = (
            {planet: PlanetData(period + 1, 2.0) for planet, period in PERIODS.items()},
            {},
        )
        info = load_planet_info(TODAY)
        fetch.assert_called_once_with(TODAY)
        self.assertEqual(info.periods["Mercury"], PERIODS["Mercury"] + 1)
        self.assertAlmostEqual(info.distances_km["Mars"], 2.0 * 149_597_870.7)
        self.assertEqual(info.fallback_planets, [])

    @patch("features.cosmic_age.fetch_all_planets")
    def test_falls_back_for_failed_planets(self, fetch):
        fetch.return_value = ({"Venus": PlanetData(224.7, 0.5)}, {"Mercury": "error"})
        info = load_planet_info(TODAY)
        self.assertEqual(info.periods["Mercury"], PERIODS["Mercury"])
        self.assertIsNone(info.distances_km["Mercury"])
        self.assertEqual(len(info.fallback_planets), 7)
        self.assertNotIn("Venus", info.fallback_planets)

    @patch("features.cosmic_age.fetch_all_planets", return_value=({}, {}))
    def test_all_fallback_still_has_eight_planets(self, _fetch):
        info = load_planet_info(TODAY)
        self.assertEqual(info.periods, PERIODS)
        self.assertEqual(len(info.fallback_planets), 8)


class TableTests(unittest.TestCase):
    def test_shows_years_and_days(self):
        table = format_age_table(8246, make_info())
        self.assertIn("93 ปี 64 วัน", table)
        self.assertNotIn("93.74", table)

    def test_shows_distance_or_dash(self):
        distances = {planet: None for planet in PERIODS}
        distances["Neptune"] = 4_429_800_000.0
        table = format_age_table(8246, make_info(distances))
        self.assertIn("4,429.8 ล้าน กม.", table)
        self.assertIn("—", table)

    def test_rows_are_aligned(self):
        table = format_age_table(8000, make_info())
        lines = table.splitlines()
        self.assertEqual(len(lines), 3 + 8 + 1)
        widths = {_display_width(line) for line in lines}
        self.assertEqual(len(widths), 1, "ทุกบรรทัดในตารางต้องกว้างเท่ากัน")

    def test_thai_marks_have_no_width(self):
        self.assertEqual(_display_width("ดาวพุธ"), 5)


if __name__ == "__main__":
    unittest.main()
