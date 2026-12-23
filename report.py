"""Generate a Markdown report with per-case and per-slice comparisons."""

import argparse
import html
import json
from pathlib import Path

from infer import MODEL, PROMPTS, REVISION, ROOT
from scoring import baseline, score
from chart import chart
from review import review_queue


def display(answer):
    return html.escape(str(answer)).replace("|", "&#124;").replace("\n", " ").replace("`", "&#96;")


def evaluate(cases, data=None):
    runs = {"Largest amount": [{"id": row["id"], "answer": baseline(row["text"])} for row in cases]}
    if data is not None:
        if (data.get("model"), data.get("revision"), data.get("prompts")) != (MODEL, REVISION, PROMPTS):
            raise ValueError("Model or prompt metadata mismatch")
        if set(data["predictions"]) != set(PROMPTS):
            raise ValueError("Both prompts are required")
        for key in PROMPTS:
            runs[key.title()] = data["predictions"][key]
    return {name: score(cases, predictions) for name, predictions in runs.items()}


def render(cases, data=None):
    reports = evaluate(cases, data)
    lines = ["# Invoice extraction results", "",
             "One exact match per synthetic invoice. Correctly returning UNKNOWN also counts.", "",
             "| Method | Correct | Wrong amount | Unneeded UNKNOWN | Invalid |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for name, r in reports.items():
        lines.append(f"| {name} | {r['correct']}/{r['total']} | {r['wrong_amount']} | "
                     f"{r['abstained']} | {r['invalid']} |")

    if data:
        lines += ["", f"Model · {MODEL} · Transformers {display(data['transformers'])} · "
                  f"PyTorch {display(data['torch'])} · CPU, greedy decoding"]
        run_id = str(data.get("run_id"))
        if run_id.isdigit():
            lines.append(f"[Inference run](https://github.com/AKhi00027/invoice-eval/actions/runs/{run_id})")
    lines += ["", "## Correct by invoice type", "",
              "| Type | " + " | ".join(reports) + " |", "| --- |" + " ---: |" * len(reports)]
    for group in dict.fromkeys(c["slice"] for c in cases):
        cells = []
        for r in reports.values():
            rows = [row for row in r["rows"] if row["slice"] == group]
            cells.append(f"{sum(row['outcome'] == 'correct' for row in rows)}/{len(rows)}")
        lines.append(f"| {display(group)} | " + " | ".join(cells) + " |")

    result = review_queue(cases)
    lines += ["", "## Separate field rule", "",
              "Suggest a value only beside one recognised balance label. Send all other cases for review.",
              "", f"- Correct suggestions · {len(result['correct'])}",
              f"- Wrong suggestions · {len(result['wrong'])}",
              f"- Review queue · {len(result['review'])} of {len(cases)}",
              "", "Review IDs · " + ", ".join(map(display, result["review"])),
              "", "A review is unscored. Coverage and correctness are reported separately."]
    lines += ["", "## Individual predictions", "",
              "Expected amounts are in rupees. A check mark means an exact match after parsing.", "",
              "| ID | Expected | " + " | ".join(reports) + " |", "| --- | ---: |" + " --- |" * len(reports)]
    for i, case in enumerate(cases):
        p = case["expected_paise"]
        expected = "UNKNOWN" if p is None else f"{p // 100}.{p % 100:02d}"
        cells = []
        for r in reports.values():
            row = r["rows"][i]
            flag = "✓" if row["outcome"] == "correct" else row["outcome"].replace("_", " ")
            cells.append(f"{display(row['answer']).strip() or '(empty)'} · {flag}")
        lines.append(f"| {display(case['id'])} | {expected} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", nargs="?", type=Path)
    parser.add_argument("--chart", type=Path, help="Also export the case chart as SVG")
    args = parser.parse_args()
    corpus = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
    result = json.loads(args.predictions.read_text(encoding="utf-8")) if args.predictions else None
    if args.chart:
        args.chart.write_text(chart(evaluate(corpus, result)), encoding="utf-8")
    print(render(corpus, result))
