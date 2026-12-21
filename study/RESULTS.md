# Review decisions on synthetic cases

[Design, policy key and limitations](README.md)

## Qwen2.5 1.5B development diagnostic

- select 24/32
- compare 25/32
- interpret 24/32
- combined 16/32

## Llama 3.2 3B Instruct

| Policy | Wrong approvals /60 | Contradicted /40 | Missing /20 | Valid held /60 | Accuracy | Expected wrong / held |
|---|---:|---:|---:|---:|---:|---:|
| A | 13 | 12 | 1 | 51 | 46.7% | 12.9 / 50.2 |
| B | 25 | 18 | 7 | 33 | 51.7% | 25.0 / 35.5 |
| M | 12 | 8 | 4 | 46 | 51.7% | 13.5 / 49.0 |
| C | 9 | 6 | 3 | 52 | 49.2% | 9.0 / 54.3 |
| D | 4 | 3 | 1 | 52 | 53.3% | 4.7 / 54.3 |
| V | 30 | 20 | 10 | 0 | 75.0% | 30.0 / 0.0 |

Paired changes in percentage points. Negative values mean fewer errors. Brackets show descriptive 95% bootstrap intervals.

| Contrast | Wrong approvals | Unnecessary holds |
|---|---:|---:|
| D minus A | -15.0 [-21.7, -8.3] | +1.7 [-5.0, +8.3] |
| C minus M | -5.0 [-11.7, +1.7] | +10.0 [+3.3, +16.7] |
| D minus V | -43.3 [-53.3, -33.3] | +86.7 [+83.3, +90.0] |
| D minus C | -8.3 [-13.3, -3.3] | +0.0 [+0.0, +0.0] |
| B minus A | +20.0 [+8.3, +31.7] | -30.0 [-40.0, -20.0] |

Wrong approvals / valid holds per workflow. Each side has 12 opportunities.

| Domain | A | B | M | C | D | V |
|---|---|---|---|---|---|---|
| spark | 0 / 12 | 4 / 8 | 0 / 11 | 0 / 12 | 0 / 12 | 6 / 0 |
| migration | 0 / 12 | 2 / 10 | 0 / 12 | 0 / 12 | 0 / 12 | 6 / 0 |
| campaign | 5 / 6 | 5 / 6 | 0 / 11 | 2 / 10 | 0 / 10 | 6 / 0 |
| rollback | 0 / 12 | 2 / 9 | 0 / 11 | 0 / 12 | 0 / 12 | 6 / 0 |
| research | 8 / 9 | 12 / 0 | 12 / 1 | 7 / 6 | 4 / 6 | 6 / 0 |

Exploratory direct review plus verifier (added after viewing results) had 8/60 wrong approvals and 51/60 valid holds, accuracy 50.8%.

All four prompts per task together took 331.8 s of wall time inside scoring, median 2.60 s, p95 4.17 s. Process CPU time was 1959.0 s. Across 480 scores, 42,432 input tokens included 31,855 reused tokens. No paid API calls.

## Qwen2.5 7B Instruct

| Policy | Wrong approvals /60 | Contradicted /40 | Missing /20 | Valid held /60 | Accuracy | Expected wrong / held |
|---|---:|---:|---:|---:|---:|---:|
| A | 24 | 20 | 4 | 1 | 79.2% | 24.7 / 1.0 |
| B | 33 | 24 | 9 | 0 | 72.5% | 32.6 / 0.0 |
| M | 31 | 22 | 9 | 0 | 74.2% | 30.5 / 0.0 |
| C | 31 | 24 | 7 | 0 | 74.2% | 30.7 / 0.0 |
| D | 11 | 7 | 4 | 0 | 90.8% | 10.9 / 0.0 |
| V | 30 | 20 | 10 | 0 | 75.0% | 30.0 / 0.0 |

Paired changes in percentage points. Negative values mean fewer errors. Brackets show descriptive 95% bootstrap intervals.

| Contrast | Wrong approvals | Unnecessary holds |
|---|---:|---:|
| D minus A | -21.7 [-31.7, -11.7] | -1.7 [-5.0, +0.0] |
| C minus M | +0.0 [-5.0, +5.0] | +0.0 [+0.0, +0.0] |
| D minus V | -31.7 [-38.3, -25.0] | +0.0 [+0.0, +0.0] |
| D minus C | -33.3 [-43.3, -23.3] | +0.0 [+0.0, +0.0] |
| B minus A | +15.0 [+8.3, +21.7] | -1.7 [-5.0, +0.0] |

Wrong approvals / valid holds per workflow. Each side has 12 opportunities.

| Domain | A | B | M | C | D | V |
|---|---|---|---|---|---|---|
| spark | 0 / 0 | 1 / 0 | 0 / 0 | 1 / 0 | 0 / 0 | 6 / 0 |
| migration | 12 / 0 | 12 / 0 | 12 / 0 | 12 / 0 | 6 / 0 | 6 / 0 |
| campaign | 4 / 0 | 10 / 0 | 9 / 0 | 10 / 0 | 5 / 0 | 6 / 0 |
| rollback | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 0 / 0 | 6 / 0 |
| research | 4 / 1 | 6 / 0 | 6 / 0 | 4 / 0 | 0 / 0 | 6 / 0 |

Exploratory direct review plus verifier (added after viewing results) had 6/60 wrong approvals and 1/60 valid holds, accuracy 94.2%.

All four prompts per task together took 736.1 s of wall time inside scoring, median 5.93 s, p95 8.36 s. Process CPU time was 4389.2 s. Across 480 scores, 44,800 input tokens included 33,393 reused tokens. No paid API calls.
