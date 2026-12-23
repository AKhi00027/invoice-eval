# Evaluating a proposed invoice assistant

[Quick start](README.md) · [Report](RESULTS.md) · [Model configuration](infer.py)

A billing team wants to prefill the outstanding amount. Choosing a valid-looking number can still misstate the debt. The question is whether to allow unattended entry, suggest an amount for review or leave the field blank.

## Experiment

```mermaid
flowchart TD
    D["24 invoice texts"] --> H["Largest currency amount"]
    D --> M["FLAN-T5 Small"]
    M --> A["Direct prompt"]
    M --> B["Explicit prompt"]
    A --> J["Match answers by ID"]
    B --> J
    H --> J
    K["Labelled balances"] --> J
    J --> G["Classify amount errors"]
    D --> F["Single field rule"]
    F --> R["Suggest or defer"]
    K --> R
    G --> X["Release review"]
    R --> X
```

- **Input.** Six cases each cover straightforward bills, discounts, part payments and absent balances. Each request supplies the invoice text to the model. Expected balances stay in the scorer.
- **Model.** [FLAN-T5 Small](https://huggingface.co/google/flan-t5-small/tree/0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab) runs on CPU with greedy decoding, one beam and up to 24 generated tokens. The [saved run](predictions.json) records prompts, package versions, source commit and raw responses.
- **Scoring.** The [parser](scoring.py) compares integer paise, accepts Indian and Western digit grouping, and rejects ambiguous output. Only `UNKNOWN` is a valid abstention. A zero balance is a real amount. An explicit amount is required even if subtraction looks easy.
- **Review rule.** The [alternative](review.py) accepts one currency field beside a recognised label and defers on certain time or status cues. It was designed with these examples visible. Nine correct suggestions out of nine cover only 37.5% of the data. A deferral earns no credit.

## Why the release stopped

The explicit prompt produced a parseable number for every case. It missed all six part payments and supplied an amount on all six documents with no current balance. Changing the prompt improved the format and left the wrong-amount count unchanged. Passing CI means the evaluation reproduced its evidence. The proposed unattended workflow still fails this review.

## Run fresh inference

The offline replay uses only Python. For new predictions on Linux, create a Python 3.11 virtual environment and run these commands. They download PyTorch, Transformers and public model weights. The invoice text is processed on the local CPU.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python infer.py
python report.py fresh.json
```

## Try a change

Compare D04 with M03. What happens if the parser accepts 0 as a synonym for UNKNOWN? A genuine zero can disappear, and a missing amount can turn into a false success. Add a test before changing the parser.

For a production study, freeze the rules first, separate templates by vendor across evaluation sets, and measure wrong suggestions and review workload on independently labelled invoices. The 24 examples here cannot establish production accuracy.
