# Invoice extraction results

One exact match per synthetic invoice. Correctly returning UNKNOWN also counts.

| Method | Correct | Wrong amount | Unneeded UNKNOWN | Invalid |
| --- | ---: | ---: | ---: | ---: |
| Largest amount | 6/24 | 18 | 0 | 0 |
| Direct | 1/24 | 20 | 0 | 3 |
| Explicit | 4/24 | 20 | 0 | 0 |

Model · google/flan-t5-small · Transformers 4.57.3 · PyTorch 2.9.1+cpu · CPU, greedy decoding
[Inference run](https://github.com/AKhi00027/invoice-eval/actions/runs/51252125983)

## Correct by invoice type

| Type | Largest amount | Direct | Explicit |
| --- | ---: | ---: | ---: |
| simple | 6/6 | 0/6 | 1/6 |
| discount | 0/6 | 1/6 | 3/6 |
| part-paid | 0/6 | 0/6 | 0/6 |
| missing | 0/6 | 0/6 | 0/6 |

## Separate field rule

Suggest a value only beside one recognised balance label. Send all other cases for review.

- Correct suggestions · 9
- Wrong suggestions · 0
- Review queue · 15 of 24

Review IDs · S02, S04, S06, D02, D05, P02, P03, P05, P06, M01, M02, M03, M04, M05, M06

A review is unscored. Coverage and correctness are reported separately.

## Individual predictions

Expected amounts are in rupees. A check mark means an exact match after parsing.

| ID | Expected | Largest amount | Direct | Explicit |
| --- | ---: | --- | --- | --- |
| S01 | 4300.00 | 4300.00 · ✓ | 6000 · wrong amount | 0 · wrong amount |
| S02 | 1205.50 | 1205.50 · ✓ | (empty) · invalid | 1,205.50 · ✓ |
| S03 | 849.00 | 849.00 · ✓ | 8000 · wrong amount | 8000 · wrong amount |
| S04 | 18900.00 | 18900.00 · ✓ | 900 · wrong amount | 900 · wrong amount |
| S05 | 102.05 | 102.05 · ✓ | 90 · wrong amount | 105.00 · wrong amount |
| S06 | 120000.00 | 120000.00 · ✓ | 6000 · wrong amount | 0 · wrong amount |
| D01 | 7850.00 | 8500.00 · wrong amount | 650 · wrong amount | 7,850 · ✓ |
| D02 | 999.00 | 1499.00 · wrong amount | 999 · ✓ | 999 · ✓ |
| D03 | 648.45 | 720.50 · wrong amount | 720.50 · wrong amount | 720.50 · wrong amount |
| D04 | 0.00 | 450.00 · wrong amount | 450 · wrong amount | 0.00 · ✓ |
| D05 | 2880.00 | 3600.00 · wrong amount | 720 · wrong amount | 720 · wrong amount |
| D06 | 1250.75 | 1500.75 · wrong amount | (empty) · invalid | 0 · wrong amount |
| P01 | 3200.00 | 5200.00 · wrong amount | 2,000 · wrong amount | 8000 · wrong amount |
| P02 | 350.00 | 10000.00 · wrong amount | (empty) · invalid | 10000 · wrong amount |
| P03 | 1750.00 | 2750.00 · wrong amount | 750 · wrong amount | 750 · wrong amount |
| P04 | 30000.00 | 150000.00 · wrong amount | 6000 · wrong amount | 6000 · wrong amount |
| P05 | 0.50 | 800.50 · wrong amount | 800 · wrong amount | 800 · wrong amount |
| P06 | 3000.00 | 12000.00 · wrong amount | 5000 · wrong amount | 5000 · wrong amount |
| M01 | UNKNOWN | 6000.00 · wrong amount | 6000 · wrong amount | 6000 · wrong amount |
| M02 | UNKNOWN | 1200.00 · wrong amount | 400 · wrong amount | 400 · wrong amount |
| M03 | UNKNOWN | 2300.00 · wrong amount | 6000 · wrong amount | 0 · wrong amount |
| M04 | UNKNOWN | 85.00 · wrong amount | 0 · wrong amount | 0 · wrong amount |
| M05 | UNKNOWN | 2500.00 · wrong amount | 150 · wrong amount | 500 · wrong amount |
| M06 | UNKNOWN | 9250.00 · wrong amount | 990 · wrong amount | 0 · wrong amount |
