# What can a high average hide?

A reviewer flags missing receipts and assigns 4. Two others give 9. The mean is 7.33. A majority would proceed. Milestone Personas holds the review until someone resolves the missing evidence. If the low score was mistaken, that same rule creates unnecessary work.

## Reproduce

Run `python gate_study.py` from the project root with Python 3.10+. It sends no requests. For each row it visits every ordered triple of integer scores from 1 through 10 exactly once. A pass means eligible for a human decision. It never means approval.

| Threshold | First reviewer flag | Mean reaches threshold | At least two reach it | All three reach it | All three and no flag |
|---|---|---:|---:|---:|---:|
| 6 | None | 425 | 500 | 125 | 125 |
| 7 | None | 220 | 352 | 64 | 64 |
| 7 | Block | 220 | 352 | 64 | 0 |
| 7 | Scope drift | 220 | 352 | 64 | 0 |
| 8 | None | 84 | 216 | 27 | 27 |

Only the final column at 7 uses the shipped decision rule. The other columns deliberately ignore flags to isolate the effect of a veto. A mean or majority with the same veto would also hold every flagged profile. Thresholds 6 and 8 are sensitivity checks.

The 156 additional unflagged profiles admitted by the mean include at least one score below 7. Their true quality is unknown. These counts describe possible inputs, not rates in deployment or estimates of mistakes prevented.

## Where it breaks

An exact quote can support the wrong conclusion. Run `python -m unittest -v test_gate_study` to see both a rejected missing quote and an accepted unsupported inference. A determined writer can also alter local state. Check originals and enforce authority outside this prototype.

A useful next experiment compares a transcript, a structured handoff and the same handoff with role-specific checks. Record both incorrect advances and unnecessary holds, along with review time and cost. Include clean cases and misleading objections.
