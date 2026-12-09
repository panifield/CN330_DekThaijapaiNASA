"""Tests for features.cosmic_age — รันด้วย: python -m unittest discover tests"""

import unittest
from datetime import date

from features.cosmic_age import (
    PLANET_ORBITAL_PERIODS,
    _display_width,
    calculate_planet_ages,
    days_until_next_birthday,
    earth_days_since,
    format_age_table,
    parse_birth_date,
    split_planet_age,
)

TODAY = date(2026, 12, 9)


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


class AgeCalculationTests(unittest.TestCase):
    def test_earth_days(self):
        self.assertEqual(earth_days_since(date(2026, 12, 1), TODAY), 8)

    def test_has_all_eight_planets(self):
        self.assertEqual(len(calculate_planet_ages(1000)), 8)

    def test_earth_age_matches_calendar_years(self):
        days = earth_days_since(date(2004, 12, 9), TODAY)
        self.assertAlmostEqual(calculate_planet_ages(days)["Earth"], 22.0, delta=0.01)

    def test_inner_planets_give_older_ages(self):
        ages = calculate_planet_ages(8000)
        self.assertGreater(ages["Mercury"], ages["Earth"])
        self.assertGreater(ages["Earth"], ages["Neptune"])

    def test_zero_days(self):
        self.assertTrue(all(age == 0 for age in calculate_planet_ages(0).values()))

    def test_days_until_next_birthday(self):
        period = PLANET_ORBITAL_PERIODS["Mercury"]
        self.assertEqual(days_until_next_birthday(0, "Mercury"), round(period))
        self.assertEqual(days_until_next_birthday(80, "Mercury"), round(period - 80))


class SplitPlanetAgeTests(unittest.TestCase):
    def test_mercury_years_and_days(self):
        self.assertEqual(split_planet_age(100, "Mercury"), (1, 12))

    def test_zero_days(self):
        self.assertEqual(split_planet_age(0, "Earth"), (0, 0))

    def test_less_than_one_orbit(self):
        self.assertEqual(split_planet_age(8246, "Neptune"), (0, 8246))

    def test_parts_add_up_for_every_planet(self):
        days = 8246
        for planet, period in PLANET_ORBITAL_PERIODS.items():
            with self.subTest(planet=planet):
                years, remaining = split_planet_age(days, planet)
                self.assertLess(remaining, period)
                self.assertLessEqual(years * period + remaining, days)
                self.assertGreater(years * period + remaining + 1, days)


class TableTests(unittest.TestCase):
    def test_shows_years_and_days(self):
        days = 8246
        table = format_age_table(days, calculate_planet_ages(days))
        self.assertIn("93 ปี 64 วัน", table)
        self.assertNotIn("93.74", table)

    def test_rows_are_aligned(self):
        days = 8000
        table = format_age_table(days, calculate_planet_ages(days))
        lines = table.splitlines()
        self.assertEqual(len(lines), 3 + 8 + 1)
        widths = {_display_width(line) for line in lines}
        self.assertEqual(len(widths), 1, "ทุกบรรทัดในตารางต้องกว้างเท่ากัน")

    def test_thai_marks_have_no_width(self):
        self.assertEqual(_display_width("ดาวพุธ"), 5)


if __name__ == "__main__":
    unittest.main()
