"""Tests for features.cosmic_twin — รันด้วย: python -m unittest tests.test_cosmic_twin."""

import unittest
from dataclasses import dataclass

from features.cosmic_twin import PLANETS, QUESTIONS, calculate_scores, determine_solar_twin, format_result, run_cosmic_twin


PRIMARY_ANSWERS = {
    "mercury": [1, 1, 1, 1, 1, 1],
    "venus": [2, 2, 2, 2, 2, 2],
    "earth": [3, 3, 3, 3, 3, 3],
    "mars": [4, 4, 4, 4, 4, 4],
    "jupiter": [5, 5, 5, 5, 5, 5],
    "saturn": [6, 6, 6, 6, 6, 6],
}
COMBINATION_ANSWERS = {
    "uranus": [1, 4, 1, 4, 1, 4],
    "neptune": [2, 3, 2, 3, 2, 3],
    "pluto": [4, 6, 4, 6, 4, 6],
}


@dataclass(frozen=True)
class FakeNasaImage:
    title: str = "Jupiter in NASA Archive"
    description: str = "A NASA image of Jupiter with its atmospheric bands."
    preview_url: str | None = "https://images.example.test/jupiter.jpg"
    page_url: str = "https://images.nasa.gov/details/example-jupiter"


class QuizStructureTests(unittest.TestCase):
    def test_has_six_questions_with_six_choices_each(self):
        self.assertEqual(len(QUESTIONS), 6)
        for question in QUESTIONS:
            with self.subTest(question=question.text):
                self.assertEqual(len(question.choices), 6)


class ScoreCalculationTests(unittest.TestCase):
    def test_all_nine_planets_can_win(self):
        for planet, answers in (PRIMARY_ANSWERS | COMBINATION_ANSWERS).items():
            with self.subTest(planet=planet):
                self.assertEqual(determine_solar_twin(calculate_scores(answers)), PLANETS[planet])

    def test_rejects_missing_or_invalid_answers(self):
        with self.assertRaisesRegex(ValueError, "6"):
            calculate_scores([1, 2])
        with self.assertRaisesRegex(ValueError, "1–6"):
            calculate_scores([1, 2, 3, 4, 5, 7])

    def test_tie_uses_declared_planet_order(self):
        self.assertEqual(determine_solar_twin({key: 2 for key in PLANETS}), PLANETS["mercury"])


class DisplayTests(unittest.TestCase):
    def test_result_includes_pluto_and_score_summary(self):
        text = format_result(calculate_scores(COMBINATION_ANSWERS["pluto"]))
        self.assertIn("ดาวพลูโต (Pluto)", text)
        self.assertIn("คะแนน:", text)

    def test_interactive_quiz_retries_invalid_input(self):
        answers = iter(["x", *map(str, PRIMARY_ANSWERS["jupiter"])])
        output: list[str] = []
        run_cosmic_twin(input_fn=lambda _prompt: next(answers), output_fn=output.append)
        self.assertTrue(any("กรุณาเลือก" in line for line in output))
        self.assertTrue(any("ดาวพฤหัสบดี (Jupiter)" in line for line in output))

    def test_quiz_shows_nasa_image_for_the_result(self):
        answers = iter(map(str, PRIMARY_ANSWERS["jupiter"]))
        output: list[str] = []
        requested_planets: list[str] = []

        def fake_search(planet_name: str) -> FakeNasaImage:
            requested_planets.append(planet_name)
            return FakeNasaImage()

        run_cosmic_twin(
            input_fn=lambda _prompt: next(answers),
            output_fn=output.append,
            image_search=fake_search,
        )
        self.assertEqual(requested_planets, ["Jupiter"])
        self.assertTrue(any("NASA Image for Jupiter" in line for line in output))
        self.assertTrue(any("Jupiter in NASA Archive" in line for line in output))

    def test_user_can_quit_quiz(self):
        output: list[str] = []
        run_cosmic_twin(input_fn=lambda _prompt: "q", output_fn=output.append)
        self.assertTrue(any("ออกจาก Solar Twin" in line for line in output))


if __name__ == "__main__":
    unittest.main()
