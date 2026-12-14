"""Local final-evaluation metadata tests; all provider clients are mocked."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import baseline
import improved


class FinalEvaluationMetadataTests(unittest.TestCase):
    def test_final_output_paths_are_separate_from_historical_files(self):
        self.assertEqual(baseline.RESULTS_FILE, "results_baseline_final.json")
        self.assertEqual(improved.RESULTS_FILE, "results_improved_final.json")

    def test_baseline_uses_process_model_override_and_bounded_request(self):
        usage = SimpleNamespace(
            total_input_tokens=11,
            total_output_tokens=7,
            total_thought_tokens=3,
        )
        fake_response = SimpleNamespace(output_text="mock answer", usage=usage)
        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "test-only-placeholder",
                "GEMINI_MODEL": "gemini-3.5-flash-lite",
            },
        ), patch.object(baseline.genai, "Client") as client_factory:
            client_factory.return_value.interactions.create.return_value = fake_response
            values = baseline.call_llm("system", "question")

        self.assertEqual(values, ("mock answer", 11, 7, 3))
        kwargs = client_factory.return_value.interactions.create.call_args.kwargs
        self.assertEqual(kwargs["model"], "gemini-3.5-flash-lite")
        self.assertEqual(kwargs["timeout"], baseline.REQUEST_TIMEOUT_SECONDS)
        self.assertFalse(kwargs["automatic_continuation"])
        retry_options = client_factory.call_args.kwargs["http_options"].retry_options
        self.assertEqual(retry_options.attempts, 1)

    def test_baseline_metadata_contains_run_measurements(self):
        row = {
            "question": "q1",
            "answer": "a1",
            "model_id": "gemini-3.5-flash-lite",
            "input_tokens": 11,
            "output_tokens": 7,
            "thought_tokens": 3,
            "latency_s": 1.5,
            "local_fallback": False,
        }
        doc = baseline.build_result_document([row], "2026-12-14T12:00:00+05:30")
        self.assertEqual(doc["metadata"]["model_id"], "gemini-3.5-flash-lite")
        self.assertEqual(doc["metadata"]["question_count"], 1)
        self.assertEqual(doc["metadata"]["input_tokens"], 11)
        self.assertEqual(doc["metadata"]["output_tokens"], 7)
        self.assertEqual(doc["metadata"]["thought_tokens"], 3)
        self.assertEqual(doc["metadata"]["latency_s_total"], 1.5)
        self.assertFalse(doc["results"][0]["local_fallback"])

    def test_improved_question_11_and_14_are_local(self):
        questions = [
            line.strip()
            for line in Path("eval/questions.txt").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        with patch.object(improved, "call_llm", side_effect=AssertionError("API called")) as call:
            q11 = improved.answer(questions[10])
            q14 = improved.answer(questions[13])
        call.assert_not_called()
        for row in (q11, q14):
            self.assertTrue(row["local_fallback"])
            self.assertIsNone(row["model_id"])
            self.assertEqual(row["input_tokens"], 0)
            self.assertEqual(row["output_tokens"], 0)
            self.assertEqual(row["thought_tokens"], 0)

    def test_improved_metadata_and_resume_document(self):
        questions = ["local q1", "local q2"]

        def local_answer(question):
            return {
                "question": question,
                "answer": "local answer",
                "model_id": None,
                "input_tokens": 0,
                "output_tokens": 0,
                "thought_tokens": 0,
                "latency_s": 0.0,
                "retrieval_latency_s": 0.001,
                "local_fallback": True,
            }

        with tempfile.TemporaryDirectory() as temporary_directory:
            destination = Path(temporary_directory) / "final.json"
            improved.run_evaluation(questions, str(destination), local_answer)
            document = json.loads(destination.read_text(encoding="utf-8"))
            self.assertEqual(document["metadata"]["model_id"], improved.IMPROVED_MODEL)
            self.assertEqual(document["metadata"]["question_count"], 2)
            self.assertEqual(document["metadata"]["completed_question_count"], 2)
            self.assertEqual(document["metadata"]["local_fallback_count"], 2)
            self.assertEqual(document["metadata"]["api_request_count"], 0)
            self.assertEqual(len(document["results"]), 2)

            with patch(
                "improved.answer", side_effect=AssertionError("completed run was not skipped")
            ):
                improved.run_evaluation(questions, str(destination))


if __name__ == "__main__":
    unittest.main()
