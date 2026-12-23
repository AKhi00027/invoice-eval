import json
import unittest
from unittest.mock import Mock

from chart import chart
from infer import PROMPTS, ROOT, predict
from report import evaluate, render
from review import review_queue, suggest


class ReviewTests(unittest.TestCase):
    def test_zero_is_an_amount(self):
        self.assertEqual(suggest("Amount due now is INR 0.00."), 0)

    def test_ambiguous_or_malformed_fields_defer(self):
        for text in ("Balance due ₹100. Amount due ₹999.", "Amount due ₹1,2,3.",
                     "Payment due next week is ₹100.", "Subtotal INR 12.20.",
                     "Previous balance due ₹60.", "Amount due ₹456.789."):
            with self.subTest(text=text):
                self.assertIsNone(suggest(text))

    def test_a_wrong_suggestion_is_counted(self):
        cases = [{"id": "demo", "text": "Total payable INR 40.", "expected_paise": 4500}]
        self.assertEqual(review_queue(cases), {"correct": [], "wrong": ["demo"], "review": []})


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
        self.data = json.loads((ROOT / "predictions.json").read_text(encoding="utf-8"))

    def test_generated_prompts_contain_only_the_text(self):
        fake = Mock(return_value="UNKNOWN")
        payload = [{"id": "NEVER_SEND", "text": "Paid INR 1", "expected_paise": 98765}]
        result = predict(payload, fake)
        self.assertEqual([call.args[0] for call in fake.call_args_list],
                         [template.format(text="Paid INR 1") for template in PROMPTS.values()])
        self.assertEqual(result["direct"], [{"id": "NEVER_SEND", "answer": "UNKNOWN"}])

    def test_missing_prediction_cannot_inflate_accuracy(self):
        self.data["predictions"]["direct"].pop()
        with self.assertRaises(ValueError):
            evaluate(self.cases, self.data)

    def test_mixed_versions_rejected(self):
        self.data["prompts"]["direct"] = "unrelated prompt"
        with self.assertRaises(ValueError):
            evaluate(self.cases, self.data)

    def test_saved_report_and_chart(self):
        report = render(self.cases, self.data)
        self.assertEqual(report + "\n", (ROOT / "RESULTS.md").read_text(encoding="utf-8"))
        self.assertEqual(chart(evaluate(self.cases, self.data)),
                         (ROOT / "cases.svg").read_text(encoding="utf-8"))

    def test_release_evidence_matches_predictions(self):
        observed = evaluate(self.cases, self.data)
        self.assertEqual(observed["Explicit"]["correct"], 4)
        self.assertEqual(observed["Explicit"]["wrong_amount"], 20)
        self.assertEqual(observed["Explicit"]["invalid"], 0)
        self.assertEqual(observed["Direct"]["invalid"], 3)
        self.assertEqual(observed["Direct"]["wrong_amount"], 20)
        queue = review_queue(self.cases)
        self.assertEqual([len(queue[k]) for k in ("correct", "wrong", "review")], [9, 0, 15])

    def test_no_labels_in_answer_files(self):
        for predictions in self.data["predictions"].values():
            self.assertEqual(len(predictions), len(self.cases))
            for row in predictions:
                self.assertEqual(set(row), {"id", "answer"})
