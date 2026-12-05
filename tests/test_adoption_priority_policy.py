"""Pure policy fixtures; not empirical model or runtime acceptance."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from adoption_priority_policy import QUESTIONS, rank_candidates


def animal(animal_id, score, **changes):
    return dict({"animal_id": animal_id, "predicted_adoption_speed": score,
                 "is_active": True, "adoption_eligible": True,
                 "dewormed": "yes", "vaccinated": "yes",
                 "sterilized": "yes", "health": "healthy"}, **changes)


class PriorityPolicyTests(unittest.TestCase):
    def setUp(self):
        self.answers = dict.fromkeys(QUESTIONS, False)

    def test_hard_filter_before_rank(self):
        rows = [animal(1, 3.8, dewormed="no"), animal(2, 2.1),
                animal(3, 3.2), animal(4, 4, health="injured")]
        result = rank_candidates(rows, self.answers)
        self.assertEqual([r["animal_id"] for r in result["recommendations"]], [3, 2])
        self.assertEqual(result["excluded_ids"], [1, 4])
        self.answers["accept_not_dewormed"] = True
        self.assertEqual([r["animal_id"] for r in rank_candidates(rows, self.answers)["recommendations"]], [1, 3, 2])

    def test_each_care_condition(self):
        for question, field, value in [
            ("accept_unvaccinated", "vaccinated", "no"),
            ("accept_unsterilized", "sterilized", "no"),
            ("accept_injured", "health", "injured"),
            ("accept_not_dewormed", "dewormed", "no"),
        ]:
            with self.subTest(question=question):
                row = animal(1, 3.5, **{field: value})
                self.assertEqual(rank_candidates([row], self.answers)["excluded_ids"], [1])
                answers = dict(self.answers, **{question: True})
                self.assertEqual(len(rank_candidates([row], answers)["recommendations"]), 1)

    def test_unknowns_and_not_eligible(self):
        answers = dict.fromkeys(QUESTIONS, True)
        rows = [animal(1, 4, health="unknown"), animal(2, 4, adoption_eligible=False),
                animal(3, 4, adoption_eligible=None), animal(4, 4, is_active=False),
                animal(5, 4, dewormed="unknown"), animal(6, float("nan")),
                animal(7, 5), animal(8, None)]
        result = rank_candidates(rows, answers)
        self.assertEqual(result["recommendations"], [])
        self.assertEqual(result["excluded_ids"], [2, 4])
        self.assertEqual(result["needs_review_ids"], [1, 3, 5, 6, 7, 8])

    def test_ties_and_no_rounding(self):
        rows = [animal(9, 2.0), animal(2, 2.0), animal(7, 2.00001)]
        result = rank_candidates(rows, self.answers)["recommendations"]
        self.assertEqual([r["animal_id"] for r in result], [7, 2, 9])
        self.assertEqual([r["rank"] for r in result], [1, 2, 3])

    def test_invalid_answers(self):
        for answers in ({}, dict(self.answers, extra=True),
                        dict(self.answers, accept_injured=1)):
            with self.subTest(answers=answers), self.assertRaises(ValueError):
                rank_candidates([], answers)

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            rank_candidates([animal(1, 1), animal(1, 2)], self.answers)

    def test_no_candidates(self):
        self.assertEqual(rank_candidates([], self.answers),
                         {"recommendations": [], "excluded_ids": [], "needs_review_ids": []})


if __name__ == "__main__":
    unittest.main()
