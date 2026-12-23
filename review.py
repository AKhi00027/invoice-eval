"""A deliberately narrow alternative. Suggest a span or defer to a reviewer."""

import re

from scoring import parse_answer

FIELD = re.compile(
    r"\b(?:balance|amount|total|payment)\s+(?:due|payable)"
    r"(?:\s+(?:today|now))?(?:\s+is)?\s*[:=]?\s*"
    r"((?:INR|Rs\.?|₹)\s*[0-9][0-9,]*(?:\.[0-9]+)?)(?=\s|[.,;]?(?:\s|$))",
    re.IGNORECASE,
)


def suggest(text):
    """Require a single explicit field and defer on conflicting time or status cues."""
    if re.search(r"\b(?:cancelled|previous|old|replaced|estimate|draft|next|void|not)\b", text, re.I):
        return None
    matches = FIELD.findall(text)
    if len(matches) != 1:
        return None
    try:
        return parse_answer(matches[0])
    except ValueError:
        return None


def review_queue(cases):
    queue, correct, wrong = [], [], []
    for c in cases:
        suggestion = suggest(c["text"])
        if suggestion is None:
            queue.append(c["id"])
        elif suggestion == c["expected_paise"]:
            correct.append(c["id"])
        else:
            wrong.append(c["id"])
    return {"correct": correct, "wrong": wrong, "review": queue}
