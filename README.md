# Invoice Eval

Can a model distinguish the balance due from the original bill? An invoice for ₹10,000 may have only ₹350 left to pay.

The benchmark checks 24 synthetic invoices with discounts, deposits and missing balances. It compares a simple rule with two prompts for FLAN-T5 Small, and separates wrong amounts from invalid responses and requests for review.

[Cases](cases.json) · [Scoring](scoring.py) · [Model runs](https://github.com/AKhi00027/invoice-eval/actions/workflows/model.yml) · [Portfolio](https://github.com/AKhi00027)

```sh
python3 -m unittest discover
python3 report.py
```

The offline check needs Python 3.11+ only. To generate new predictions, run the [CPU workflow](.github/workflows/model.yml) or follow its installation steps locally and run `python3 infer.py` and `python3 report.py fresh.json`. No customer records, real transactions or paid API keys are involved.
