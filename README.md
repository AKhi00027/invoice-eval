# Invoice Eval

**Would you approve automated invoice entry?** In [case P02](cases.json), the original bill was ₹10,000 and the balance was ₹350. The model returned ₹10,000.

![On 24 synthetic invoices, the largest amount rule got 6 correct, the direct prompt 1, and the explicit prompt 4.](cases.svg)

**Decision · Keep human review.** The explicit prompt eliminated three invalid outputs, yet both prompts returned 20 wrong amounts. A narrow [field rule](review.py) suggested nine correct balances and sent 15 cases for review on this sample.

[Full report](RESULTS.md) · [Raw predictions](predictions.json) · [Model run](https://github.com/AKhi00027/invoice-eval/actions/runs/51252125983) · [Design](DESIGN.md) · [Portfolio](https://github.com/AKhi00027)

## Reproduce the results

Run from the repository root with Python 3.11+. Replay needs no packages, model download or API key.

```sh
python3 report.py predictions.json
python3 -m unittest discover
```

The [CPU workflow](.github/workflows/model.yml) ran FLAN-T5 Small with two prompts on 24 synthetic invoice texts. No payment was made. This experiment measures extraction from text. OCR and real invoices are outside its scope.
