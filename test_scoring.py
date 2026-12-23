import json
import unittest
from collections import Counter
from pathlib import Path

from scoring import baseline, parse_answer, score


class CurrencyTests(unittest.TestCase):
    def test_exact_paise_including_indian_grouping(self):
        examples = {
            "  ₹0.00  ": 0, "Rs. 0.5": 50, "12": 1200, "1205.05": 120505,
            "INR 12,34,567.89": 123456789, "1,234,567.89": 123456789,
            "Rs 9,007,199,254,740,993.01": 900719925474099301,
        }
        for raw, expected in examples.items():
            with self.subTest(raw=raw):
                self.assertEqual(parse_answer(raw), expected)

    def test_abstention_is_explicit(self):
        self.assertIsNone(parse_answer("UNKNOWN\n"))
        for raw in ("", "unknown", "N/A", None, False, 0):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_answer(raw)

    def test_ambiguous_malformed_and_foreign_values(self):
        for raw in ("1,23", "1,234,56,789", "₹1.001", "Rs. 20 and 30", "20 30",
                    "₹", "1e3", "INR -7", "Total 9", "12.", "$45", "USD 10"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_answer(raw)

    def test_baseline_ignores_dates_and_quantities(self):
        text = "Invoice 9012, 2026. Rs. 50.25 received against INR 1,205. Balance ₹1154.75."
        self.assertEqual(baseline(text), "1205.00")
        self.assertEqual(baseline("Invoice 9012"), "UNKNOWN")


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
        self.answers = []
        for case in self.cases:
            n = case["expected_paise"]
            answer = "UNKNOWN" if n is None else f"{n // 100}.{n % 100:02d}"
            self.answers.append({"id": case["id"], "answer": answer})

    def test_fixtures_cover_zero_and_missing_separately(self):
        self.assertEqual(Counter(c["slice"] for c in self.cases),
                         {"simple": 6, "discount": 6, "part-paid": 6, "missing": 6})
        self.assertEqual(len(set(c["text"] for c in self.cases)), 24)
        self.assertIn(0, [c["expected_paise"] for c in self.cases])
        for case in self.cases:
            self.assertEqual(case["expected_paise"] is None, case["slice"] == "missing")

    def test_perfect_answers_in_reverse_order_join_by_id(self):
        result = score(self.cases, self.answers[::-1])
        self.assertEqual(result["correct"], 24)
        self.assertEqual([r["id"] for r in result["rows"]], [c["id"] for c in self.cases])

    def test_distinguish_wrong_amount_abstention_and_invalid_response(self):
        self.answers[0]["answer"] = "UNKNOWN"
        self.answers[1]["answer"] = "1205.49"
        self.answers[2]["answer"] = "I think the answer is 849"
        self.answers[-1]["answer"] = "0.00"
        result = score(self.cases, self.answers)
        self.assertEqual({k: v for k, v in result.items() if k != "rows"},
                         {"total": 24, "correct": 20, "wrong_amount": 2,
                          "abstained": 1, "invalid": 1})
        self.assertEqual(result["rows"][-1]["outcome"], "wrong_amount")

    def test_baseline_is_correct_only_on_simple_invoices(self):
        guesses = [{"id": c["id"], "answer": baseline(c["text"])} for c in self.cases]
        result = score(self.cases, guesses)
        self.assertEqual(result["wrong_amount"], 18)
        for row in result["rows"]:
            self.assertEqual(row["outcome"] == "correct", row["slice"] == "simple")

    def test_missing_extra_duplicate_and_unexpected_ids(self):
        other = {"id": "BAD-ID", "answer": "0"}
        for answers in ([], self.answers[1:], self.answers + [other],
                        self.answers + self.answers[:1], self.answers[:-1] + [other],
                        [{"id": "S01"}] + self.answers[1:]):
            with self.assertRaises(ValueError):
                score(self.cases, answers)
        with self.assertRaises(ValueError):
            score(self.cases + self.cases[:1], self.answers)

    def test_invalid_gold_labels_fail_instead_of_scoring(self):
        for bad in (False, -1, 0.5, "0"):
            self.cases[0]["expected_paise"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                score(self.cases, self.answers)


if __name__ == "__main__":
    unittest.main()
