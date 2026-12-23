"""Exact rupee extraction with separate error counts for money and abstention."""

import re

_CURRENCY = r"(?:₹|INR|Rs\.?)"
# Accept ungrouped, western and Indian thousands separators.
_NUMBER = r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,2}(?:,[0-9]{2})+,[0-9]{3}|[0-9]+)"
_MONEY = rf"(?P<whole>{_NUMBER})(?:\.(?P<fraction>[0-9]{{1,2}}))?"
_ANSWER = re.compile(rf"(?:{_CURRENCY}[ \t]*)?{_MONEY}", re.IGNORECASE)
_IN_TEXT = re.compile(rf"{_CURRENCY}\s*{_MONEY}(?![0-9]|[.,][0-9])", re.IGNORECASE)


def _paise(match: re.Match) -> int:
    whole = int(match["whole"].replace(",", ""))
    fraction = (match["fraction"] or "").ljust(2, "0")
    return whole * 100 + int(fraction)


def baseline(text: str) -> str:
    """Select the largest currency-marked value, ignoring its role on the invoice."""
    amount = max((_paise(m) for m in _IN_TEXT.finditer(text)), default=None)
    if amount is None:
        return "UNKNOWN"
    return f"{amount // 100}.{amount % 100:02d}"


def parse_answer(raw: str) -> int | None:
    """Return integer paise for a single amount or None for explicit abstention."""
    if not isinstance(raw, str):
        raise ValueError("Answer must be text")
    value = raw.strip()
    if value == "UNKNOWN":
        return None
    match = _ANSWER.fullmatch(value)
    if not match:
        raise ValueError("Expected one INR amount or UNKNOWN")
    return _paise(match)


def _by_id(records, fields):
    if not isinstance(records, list) or not records:
        raise ValueError("Expected a non-empty list of records")
    index = {}
    for record in records:
        if not isinstance(record, dict) or set(record) != fields:
            raise ValueError(f"Required fields: {sorted(fields)}")
        key = record["id"]
        if not isinstance(key, str) or not key.strip() or key in index:
            raise ValueError("Missing or duplicate ID")
        index[key] = record
    return index


def score(cases: list, predictions: list) -> dict:
    """Reject incomplete runs. Count malformed answers as model errors."""
    labels = _by_id(cases, {"id", "slice", "text", "expected_paise"})
    answers = _by_id(predictions, {"id", "answer"})
    if labels.keys() != answers.keys():
        raise ValueError("Prediction IDs must match the case IDs exactly")

    counts = {"correct": 0, "wrong_amount": 0, "abstained": 0, "invalid": 0}
    rows = []
    for key, case in labels.items():
        if not all(isinstance(case[k], str) and case[k].strip() for k in ("slice", "text")):
            raise ValueError(f"Missing slice or invoice text for {key}")
        expected = case["expected_paise"]
        if expected is not None and (type(expected) is not int or expected < 0):
            raise ValueError(f"Expected non-negative integer paise or null for {key}")
        answer = answers[key]["answer"]
        try:
            actual = parse_answer(answer)
        except ValueError:
            outcome = "invalid"
        else:
            if actual == expected:
                outcome = "correct"
            elif actual is None:
                outcome = "abstained"
            else:
                outcome = "wrong_amount"
        counts[outcome] += 1
        rows.append({"id": key, "slice": case["slice"], "expected_paise": expected,
                     "answer": answer, "outcome": outcome})
    return {"total": len(rows), **counts, "rows": rows}
