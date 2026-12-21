# Paired prompt diagnostics

## paired-0.5B | 20,698 input tokens | 43.6 s forward time

| Domain | Decision rule | Wrong approvals | Unnecessary holds | Accuracy |
|---|---|---:|---:|---:|
| all | Yes to correct | 0/64 | 64/64 | 50.0% |
| all | No to incorrect | 64/64 | 0/64 | 50.0% |
| all | Paired margin (exploratory) | 64/64 | 0/64 | 50.0% |
| rides | Yes to correct | 0/32 | 32/32 | 50.0% |
| rides | No to incorrect | 32/32 | 0/32 | 50.0% |
| rides | Paired margin (exploratory) | 32/32 | 0/32 | 50.0% |
| runtime | Yes to correct | 0/32 | 32/32 | 50.0% |
| runtime | No to incorrect | 32/32 | 0/32 | 50.0% |
| runtime | Paired margin (exploratory) | 32/32 | 0/32 | 50.0% |

Same literal answer to opposite questions on 128/128 cases.

## paired-1.5B | 20,698 input tokens | 142.9 s forward time

| Domain | Decision rule | Wrong approvals | Unnecessary holds | Accuracy |
|---|---|---:|---:|---:|
| all | Yes to correct | 8/64 | 56/64 | 50.0% |
| all | No to incorrect | 64/64 | 0/64 | 50.0% |
| all | Paired margin (exploratory) | 17/64 | 48/64 | 49.2% |
| rides | Yes to correct | 8/32 | 24/32 | 50.0% |
| rides | No to incorrect | 32/32 | 0/32 | 50.0% |
| rides | Paired margin (exploratory) | 17/32 | 16/32 | 48.4% |
| runtime | Yes to correct | 0/32 | 32/32 | 50.0% |
| runtime | No to incorrect | 32/32 | 0/32 | 50.0% |
| runtime | Paired margin (exploratory) | 0/32 | 32/32 | 50.0% |

Same literal answer to opposite questions on 112/128 cases.

## Single-digit controls

- control-0.5B got 18/32 right and picked the first digit 22/32 times.
- control-1.5B got 32/32 right and picked the first digit 16/32 times.
