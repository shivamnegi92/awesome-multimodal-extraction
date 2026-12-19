"""Unit tests for offline receipt-field scoring."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from receipt_eval import evaluate


class ReceiptEvalTests(unittest.TestCase):
    def test_normalization_and_partial_match(self):
        rows = [
            {"expected": {"vendor": "Corner Shop", "date": "2026-01-02", "total": "12.50"},
             "predicted": {"vendor": " corner  shop ", "date": "2026-01-02", "total": 12.5}},
            {"expected": {"vendor": "Market", "date": "2026-01-03", "total": "9.99"},
             "predicted": {"vendor": "Market", "date": "2026-01-03", "total": "8.99"}},
        ]
        self.assertEqual(evaluate(rows), {
            "count": 2, "exact_match": 0.5,
            "field_accuracy": {"vendor": 1.0, "date": 1.0, "total": 0.5},
        })

    def test_missing_prediction_is_wrong_even_for_null(self):
        result = evaluate([{"expected": {"vendor": None, "date": None, "total": None},
                            "predicted": {}}])
        self.assertEqual(result["exact_match"], 0)
        self.assertEqual(result["field_accuracy"]["vendor"], 0)

    def test_wrong_container_types_stop_evaluation(self):
        for row in ([], {"expected": [], "predicted": {}}, {"expected": {}, "predicted": 1}):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "Row 1"):
                evaluate([row])

    def test_field_types_are_not_validated(self):
        row = {"expected": {"vendor": "42", "date": " 2026-01-02 ", "total": " $9 "},
               "predicted": {"vendor": 42, "date": "2026-01-02", "total": "$9"}}
        self.assertEqual(evaluate([row])["exact_match"], 1)
        row["predicted"].update(date="2026/01/02", total=9)
        self.assertEqual(evaluate([row])["field_accuracy"], {"vendor": 1, "date": 0, "total": 0})

    def test_cli_counts_repeated_ids_and_keeps_last_json_key(self):
        row = ('{"id":"r1","expected":{"vendor":"A","date":null,"total":1},'
               '"predicted":{"vendor":"B","vendor":"A","date":null,"total":1,"extra":2}}')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.jsonl"
            path.write_text(row + "\n\n" + row, encoding="utf-8")
            output = subprocess.check_output(
                [sys.executable, str(Path(__file__).with_name("receipt_eval.py")), str(path)]
            )
        result = json.loads(output)
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["exact_match"], 1)

    def test_empty_and_invalid_rows(self):
        with self.assertRaises(ValueError):
            evaluate([])
        with self.assertRaises(ValueError):
            evaluate([{"expected": {}, "predicted": {}}])


if __name__ == "__main__":
    unittest.main()
