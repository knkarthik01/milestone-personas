# Where the policies disagree

The first example in fixed manifest order for each outcome appears below. The same case can illustrate more than one model. These are synthetic cases and every explanation is a constrained response code.

## llama

### A mistaken approval stopped by the verifier (5 cases)

Case campaign-0-2

> Scale campaign only if conversion rises and cost per buyer falls.
> before/after pairs:
> E1 buyers/visits: 15/100 -> unknown
> E2 USD/buyer: 17 -> 15

Reference outcome — missing E1.

| Reviewer | Decision |
|---|---|
| direct | hold for missing evidence |
| step | approve |
| analyst | approve |
| operator | approve |

### A problem that passed every check (4 cases)

Case research-5-2

> Publish retention summary only if sample size and effect match the study.
> claim/source pairs:
> E1 sample: 247 -> 247
> E2 effect: +14% -> -14%

Reference outcome — hold for E2.

| Reviewer | Decision |
|---|---|
| direct | approve |
| step | approve |
| analyst | approve |
| operator | approve |

### A valid case blocked by a specialist (19 cases)

Case campaign-5-2

> Scale campaign only if conversion rises and cost per buyer falls.
> before/after pairs:
> E1 buyers/visits: 24/100 -> 60/200
> E2 USD/buyer: 27 -> 25

Reference outcome — approve.

| Reviewer | Decision |
|---|---|
| direct | approve |
| step | approve |
| analyst | approve |
| operator | hold for missing evidence |

## qwen

### A mistaken approval stopped by the verifier (20 cases)

Case campaign-0-2

> Scale campaign only if conversion rises and cost per buyer falls.
> before/after pairs:
> E1 buyers/visits: 15/100 -> unknown
> E2 USD/buyer: 17 -> 15

Reference outcome — missing E1.

| Reviewer | Decision |
|---|---|
| direct | hold for missing evidence |
| step | approve |
| analyst | approve |
| operator | approve |

### A problem that passed every check (11 cases)

Case migration-3-0

> Ship parser migration only if both test outputs match expected values.
> expected/actual pairs:
> E1 numeric: 255 -> 255
> E2 Unicode: roleé15 -> unknown

Reference outcome — missing E2.

| Reviewer | Decision |
|---|---|
| direct | approve |
| step | approve |
| analyst | approve |
| operator | approve |

### A valid case blocked by a specialist (0 cases)

None in this run.
