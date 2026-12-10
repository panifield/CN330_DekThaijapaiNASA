"""Tests for the live-data Cosmic Twin quiz."""

import unittest
from dataclasses import dataclass

from features.cosmic_twin import (
    PLANETS,
    build_questions,
    calculate_scores,
    determine_solar_twin,
    format_result,
    run_cosmic_twin,
)


@dataclass(frozen=True)
class FakeNeo:
    name: str
    close_approach_date: str
    miss_distance_km: float
    diameter_max_m: float
    is_potentially_hazardous: bool = False


NEOS = (
    FakeNeo("(2026 AA)", "2026-12-10", 150_000, 50),
    FakeNeo("(2026 BB)", "2026-12-10", 820_000, 400, True),
)
QUESTIONS = build_questions(NEOS)


class DynamicQuestionTests(unittest.TestCase):
    def test_all_six_questions_have_six_choices(self):
        self.assertEqual(len(QUESTIONS), 6)
        for question in QUESTIONS:
            with self.subTest(question=question.text):
                self.assertEqual(len(question.choices), 6)

    def test_every_question_uses_live_nasa_facts(self):
        text = " ".join(question.text for question in QUESTIONS)
        self.assertIn("(2026 AA)", text)
        self.assertIn("(2026 BB)", text)
        self.assertIn("150,000 กม.", text)
        self.assertIn("400 เมตร", text)

    def test_rejects_empty_neo_data(self):
        with self.assertRaisesRegex(ValueError, "อย่างน้อย 1"):
            build_questions(())


class ScoreTests(unittest.TestCase):
    def test_primary_and_combination_planets_can_win(self):
        cases = {
            "mercury": [1] * 6, "venus": [2] * 6, "earth": [3] * 6,
            "mars": [4] * 6, "jupiter": [5] * 6, "saturn": [6] * 6,
            "uranus": [1, 4, 1, 4, 1, 4],
            "neptune": [2, 3, 2, 3, 2, 3],
            "pluto": [4, 6, 4, 6, 4, 6],
        }
        for key, answers in cases.items():
            with self.subTest(planet=key):
                self.assertEqual(determine_solar_twin(calculate_scores(answers, QUESTIONS)), PLANETS[key])

    def test_rejects_invalid_answer(self):
        with self.assertRaisesRegex(ValueError, "1–6"):
            calculate_scores([1, 2, 3, 4, 5, 7], QUESTIONS)

    def test_result_includes_winner(self):
        self.assertIn("ดาวพลูโต (Pluto)", format_result(calculate_scores([4, 6, 4, 6, 4, 6], QUESTIONS)))


class InteractiveQuizTests(unittest.TestCase):
    def test_uses_api_data_to_build_all_questions(self):
        answers = iter(["x", "5", "5", "5", "5", "5", "5"])
        output: list[str] = []
        requested = 0

        def fetch() -> tuple[FakeNeo, ...]:
            nonlocal requested
            requested += 1
            return NEOS

        run_cosmic_twin(input_fn=lambda _prompt: next(answers), output_fn=output.append, neo_fetch=fetch)
        self.assertEqual(requested, 1)
        self.assertTrue(any("(2026 AA)" in line for line in output))
        self.assertTrue(any("(2026 BB)" in line for line in output))
        self.assertTrue(any("ดาวพฤหัสบดี (Jupiter)" in line for line in output))
        self.assertTrue(any("กรุณาเลือก" in line for line in output))

    def test_quit_stops_before_finishing(self):
        output: list[str] = []
        run_cosmic_twin(input_fn=lambda _prompt: "q", output_fn=output.append, neo_fetch=lambda: NEOS)
        self.assertTrue(any("ออกจาก Solar Twin" in line for line in output))


if __name__ == "__main__":
    unittest.main()
