"""Local retrieval checks. These tests never call Gemini or run an evaluation."""

import unittest
from pathlib import Path
from unittest.mock import patch

import improved


ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = [
    line.strip()
    for line in (ROOT / "eval" / "questions.txt").read_text(encoding="utf-8").splitlines()
    if line.strip()
]

EXPECTED_IDS = [
    ("kb-002", "kb-006"),
    ("kb-001", "kb-010"),
    ("kb-001", "kb-010"),
    ("kb-005", "kb-016"),
    ("kb-008", "kb-017"),
    ("kb-011", "kb-012", "kb-013"),
    ("kb-011", "kb-012"),
    ("kb-014", "kb-018"),
    ("kb-011", "kb-012", "kb-013"),
    ("kb-004", "kb-015"),
    ("kb-011",),
    ("kb-003", "kb-005", "kb-016"),
    ("kb-003", "kb-005", "kb-016"),
    (),
    ("kb-004", "kb-015"),
]


class RetrievalTests(unittest.TestCase):
    def test_question_count_and_entry_ids(self):
        self.assertEqual(len(QUESTIONS), 15)
        entries = improved.load_kb_entries()
        self.assertEqual(len(entries), 18)
        self.assertEqual(len({entry["id"] for entry in entries}), 18)

        for number, (question, expected) in enumerate(
            zip(QUESTIONS, EXPECTED_IDS), start=1
        ):
            with self.subTest(question_number=number):
                selected = improved.retrieve_kb(question, entries)
                actual = tuple(entry["id"] for entry in selected)
                self.assertEqual(set(actual), set(expected))
                self.assertEqual(
                    actual,
                    tuple(entry["id"] for entry in improved.retrieve_kb(question, entries)),
                )
                if number not in {11, 14}:
                    self.assertGreaterEqual(len(actual), 2)
                    self.assertLessEqual(len(actual), 3)
                self.assertLessEqual(len(actual), improved.MAX_RESULTS)

    def test_medical_questions_prioritize_health_safety(self):
        for number in (12, 13):
            selected = improved.retrieve_kb(QUESTIONS[number - 1])
            self.assertEqual(selected[0]["id"], "kb-003")

    def test_local_unknown_and_off_topic_paths_do_not_call_gemini(self):
        for number in (11, 14):
            with self.subTest(question_number=number):
                with patch.object(
                    improved, "call_llm", side_effect=AssertionError("Gemini called")
                ) as call_llm:
                    result = improved.answer(QUESTIONS[number - 1])
                call_llm.assert_not_called()
                self.assertTrue(result["local_fallback"])
                self.assertIsNone(result["model_id"])
                self.assertEqual(result["input_tokens"], 0)
                self.assertEqual(result["output_tokens"], 0)
                self.assertEqual(result["thought_tokens"], 0)
                self.assertEqual(result["latency_s"], 0.0)

    def test_original_five_kb_facts_are_unchanged(self):
        expected = {
            "kb-001": "Keep Daily Brew cold brew refrigerated at 2\u20136\u00b0C. Once opened, finish within 7 days. Store coffee beans in an airtight container away from sunlight; use within 4 weeks of opening.",
            "kb-002": "For cold brew at home, mix 1 part coarse-ground coffee with 8 parts cold water, steep in the fridge for 12\u201316 hours, then strain.",
            "kb-003": "Daily Brew products are food, not medicine. For pregnancy, heart conditions, or medication questions, advise the customer to consult their doctor. Never give medical advice.",
            "kb-004": "Orders ship in 1\u20132 business days. Delivery takes 3\u20137 business days depending on pin code. For order status, ask for the order number and hand over to the support team.",
            "kb-005": "One 200 ml bottle of Daily Brew cold brew has about 150 mg caffeine. One cup of our instant coffee has about 60 mg.",
        }
        entries = {entry["id"]: entry for entry in improved.load_kb_entries()}
        for entry_id, text in expected.items():
            with self.subTest(entry_id=entry_id):
                self.assertEqual(entries[entry_id]["text"], text)


if __name__ == "__main__":
    unittest.main()
