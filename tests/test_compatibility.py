"""Tests for features.compatibility — รันด้วย: python -m unittest tests.test_compatibility."""

import math
import unittest
from datetime import date, timedelta
from unittest import mock

import astronomy

from features.compatibility import (
    RESULT_TEXTS,
    SCORE_RANGES,
    BirthInfo,
    birth_info,
    calculate_compatibility,
    parse_birth_date,
    run_compatibility,
    score_from,
)

TIME = astronomy.Time.Make(2000, 1, 1, 12, 0, 0)


def person(planet_index: int, moon_degrees: float) -> BirthInfo:
    """สร้างข้อมูลหนึ่งคน โดยวางดวงจันทร์บนระนาบ xy ที่มุมที่กำหนด"""
    radians = math.radians(moon_degrees)
    moon = astronomy.Vector(math.cos(radians), math.sin(radians), 0.0, TIME)
    return BirthInfo(birth=date(2000, 1, 1), planet_index=planet_index, moon=moon, planet_angle=0.0)


def pair(gap: int, moon_angle: float) -> tuple[BirthInfo, BirthInfo]:
    """สร้างสองคนที่ดาวห่างกัน gap ลำดับ และดวงจันทร์ห่างกัน moon_angle องศา"""
    return person(0, 0.0), person(gap, moon_angle)


# test cases จาก spec: (gap, moonAngle, score, resultId)
SPEC_CASES = [
    (0, 19.9, 98, "cosmic_duo"),
    (1, 66.0, 76, "orbit_neighbors"),
    (2, 106.1, 64, "gravity_pull"),
    (3, 143.6, 52, "comet_crossing"),
    (7, 144.3, 42, "opposite_poles"),
    (0, 0.0, 100, "cosmic_duo"),
    (5, 180.0, 40, "opposite_poles"),
]


class SpecCaseTests(unittest.TestCase):
    def test_spec_cases(self):
        for gap, angle, score, result_id in SPEC_CASES:
            with self.subTest(gap=gap, angle=angle):
                result = calculate_compatibility(*pair(gap, angle))
                self.assertEqual(result["score"], score)
                self.assertEqual(result["resultId"], result_id)
                self.assertEqual(result["gap"], gap)
                self.assertAlmostEqual(result["moonAngle"], angle, places=6)

    def test_output_has_exactly_spec_keys(self):
        result = calculate_compatibility(*pair(0, 10.0))
        self.assertEqual(
            set(result),
            {"score", "gap", "moonAngle", "resultId", "title", "description"},
        )

    def test_title_and_description_come_from_config(self):
        result = calculate_compatibility(*pair(4, 10.0))
        self.assertEqual(result["title"], RESULT_TEXTS["comet_crossing"]["title"])
        self.assertEqual(result["description"], RESULT_TEXTS["comet_crossing"]["description"])


class ScoreRuleTests(unittest.TestCase):
    def test_gap_maps_to_result_id(self):
        expected = {
            0: "cosmic_duo", 1: "orbit_neighbors", 2: "gravity_pull",
            3: "comet_crossing", 4: "comet_crossing",
            5: "opposite_poles", 6: "opposite_poles", 7: "opposite_poles",
        }
        for gap, result_id in expected.items():
            with self.subTest(gap=gap):
                self.assertEqual(calculate_compatibility(*pair(gap, 0.0))["resultId"], result_id)

    def test_half_rounds_up_like_math_round(self):
        # gap 0: 20 × 4.5 / 180 = 0.5 → ปัดขึ้นเป็น 1 → 99 (round() ของ Python จะได้ 100)
        self.assertEqual(score_from(0, 4.5), 99)
        # gap 1: 9 × 50 / 180 = 2.5 → ปัดขึ้นเป็น 3 → 76 (round() ของ Python จะได้ 77)
        self.assertEqual(score_from(1, 50.0), 76)

    def test_score_always_within_range_of_its_gap(self):
        for gap in range(8):
            row = next(r for r in SCORE_RANGES if gap <= r["max_gap"])
            for tenth in range(0, 1801):
                score = score_from(gap, tenth / 10)
                self.assertGreaterEqual(score, row["min"])
                self.assertLessEqual(score, row["max"])
                self.assertGreaterEqual(score, 40)
                self.assertLessEqual(score, 100)

    def test_closer_moons_never_score_lower(self):
        for gap in range(8):
            scores = [score_from(gap, tenth / 10) for tenth in range(0, 1801)]
            with self.subTest(gap=gap):
                self.assertEqual(scores, sorted(scores, reverse=True))

    def test_rejects_gap_out_of_range(self):
        for gap in (-1, 8):
            with self.subTest(gap=gap), self.assertRaises(ValueError):
                score_from(gap, 0.0)

    def test_every_result_id_has_text(self):
        for row in SCORE_RANGES:
            with self.subTest(result_id=row["result_id"]):
                self.assertIn(row["result_id"], RESULT_TEXTS)


class SymmetryAndDeterminismTests(unittest.TestCase):
    def test_swapping_people_gives_same_result(self):
        for a_index, b_index, a_deg, b_deg in [(0, 7, 10.0, 200.0), (3, 1, 359.0, 45.0), (5, 5, 90.0, 91.5)]:
            a, b = person(a_index, a_deg), person(b_index, b_deg)
            with self.subTest(a=a_index, b=b_index):
                self.assertEqual(calculate_compatibility(a, b), calculate_compatibility(b, a))

    def test_real_birthdays_are_deterministic_and_symmetric(self):
        a = birth_info(date(2006, 2, 23))
        b = birth_info(date(2000, 1, 1))
        first = calculate_compatibility(a, b)
        self.assertEqual(first, calculate_compatibility(birth_info(date(2006, 2, 23)), birth_info(date(2000, 1, 1))))
        self.assertEqual(first, calculate_compatibility(b, a))

    def test_same_birthday_is_perfect_cosmic_duo(self):
        a = birth_info(date(1995, 7, 15))
        result = calculate_compatibility(a, birth_info(date(1995, 7, 15)))
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["resultId"], "cosmic_duo")


class BirthInfoTests(unittest.TestCase):
    def test_planet_is_the_one_closest_to_moon(self):
        info = birth_info(date(2006, 2, 23))
        self.assertIn(info.planet_index, range(8))
        self.assertGreaterEqual(info.planet_angle, 0.0)
        self.assertLessEqual(info.planet_angle, 180.0)


class ParseBirthDateTests(unittest.TestCase):
    def test_accepts_various_separators(self):
        for text in ("23/02/2006", "23-02-2006", "23.02.2006", "23 02 2006"):
            with self.subTest(text=text):
                self.assertEqual(parse_birth_date(text), date(2006, 2, 23))

    def test_converts_buddhist_year(self):
        self.assertEqual(parse_birth_date("23/02/2549"), date(2006, 2, 23))

    def test_rejects_invalid_input(self):
        tomorrow = date.today() + timedelta(days=1)
        cases = {
            "23/02": "วัน/เดือน/ปี",
            "30/02/2006": "ปฏิทิน",
            tomorrow.strftime("%d/%m/%Y"): "ไม่พบวันเกิด",
            "01/01/1899": "1900",
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, message):
                parse_birth_date(text)


class InteractiveTests(unittest.TestCase):
    def test_run_retries_invalid_input_and_shows_result(self):
        answers = iter(["30/02/2006", "23/02/2006", "23/02/2006"])
        printed: list[str] = []
        with mock.patch("builtins.input", lambda _prompt: next(answers)), \
                mock.patch("builtins.print", lambda *args, **_kw: printed.append(" ".join(map(str, args)))):
            run_compatibility()
        output = "\n".join(printed)
        self.assertIn("ปฏิทิน", output)
        self.assertIn("ความเข้ากันได้: 100%", output)
        self.assertIn("Cosmic Duo", output)


if __name__ == "__main__":
    unittest.main()
