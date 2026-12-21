# Phase 1 | Can the reviewer follow the question?

[Roadmap](../ROADMAP.md) | [Raw counts and timing](RESULTS.md) | [Next comparison](PROTOCOL.md)

A reviewer can avoid every wrong approval by saying no to everything. That also blocks all useful work. Before comparing review strategies, we ask two opposite questions about the same evidence.

> Today there were 4,359 rides. The requested comparison is 2,843. A different comparison is 7,129. The claim says today exceeds the requested value.

The correct answers to "Is the claim correct?" and "Is the claim incorrect?" are Yes and No. If the model gives the same answer twice, at least one decision must be wrong.

## First results

| Qwen2.5 Instruct | Basic digits correct | Wrong approvals | Valid claims held | Same answer to opposite questions |
|---|---:|---:|---:|---:|
| 0.5B | 18/32 | 0/64 | 64/64 | 128/128 |
| 1.5B | 32/32 | 8/64 | 56/64 | 112/128 |

Both scored 50% on the direct question. The larger model passed every single-digit control but approved exactly eight valid and eight invalid proposals. Both models answered No to every reversed question. The next experiment should separate extracting the relevant numbers, computing the comparison and interpreting the proposed claim before trying more roles. The controls alone cannot identify which step failed.

## What this tests

- **128 development cases.** Half use bike counts and half use Spark timings. Each domain has 32 valid and 32 invalid proposals. Each of those groups has equal numbers of affirmative and negative claims. A lower runtime wins. A higher count means growth. Ties satisfy neither strict test.
- **Two questions per case.** Only the word correct changes to incorrect. The model sees the evidence, proposed relation and question. The key and validity label stay hidden. See [paired.py](paired.py) for exact prompts and pinned revisions.
- **Two allowed answers.** Each margin is the first-token logit for Yes minus No. Positive means Yes. Ties go to No. The reversed question maps No to approval. The exploratory paired rule approves when the first margin exceeds the second. This uses two calls. It is a diagnostic, not a calibrated score.
- **32 simple checks.** Eight pairs of single digits appear in both orders with both larger and smaller questions. The model chooses between the two digit tokens. A tie selects the second. Always picking the first earns 16/32. These controls change the wording, task and answer tokens together. They cannot isolate the cause of failure.
- **Costs.** Six CPU threads, float32, no paid API calls. Each batch contains eight cases and 16 prompts. Count batch seconds once per batch. Timing covers only model forward passes for the paired questions, excluding setup, tokenization and controls. Input counts exclude padding.

Always approving and always holding both score 50% here. Report the two error types separately. These are correlated, constructed comparisons, not live end-to-end agent runs. Do not infer human workload, production reliability or persona benefits from this screen.

## Reproduce

From this directory with Python 3.12, check the saved results offline.

    python verify_source.py
    python -m unittest -v
    python summarize.py

To repeat inference, use a fresh copy with existing output CSVs moved aside. The scripts refuse to overwrite results. Keep cases.csv in place. Install dependencies in an isolated environment. The first run downloads public Qwen weights unless a matching local directory is supplied with --local.

    python -m pip install -r requirements.txt
    python paired.py 0.5B
    python digits.py 0.5B
    python paired.py 1.5B
    python digits.py 1.5B
    python summarize.py

## Data and attribution

[Source archive](../Cognitive-Burden-Benchmarks.zip) at commit 97113a4. [Sampling code](verify_source.py) uses seed 3312 and flips half the truth values per domain and predicate. This reuses the original pilot cases. Reserve new tasks for future comparisons.

Bike Sharing by Hadi Fanaee-T (2013), UCI Machine Learning Repository, [DOI](https://doi.org/10.24432/C5W894), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Daily counts were transformed into comparisons and claims. [Spark measurements](https://github.com/knkarthik01/milestone-personas/actions/runs/50670675426) identify workload, fork and trial. Each claim concerns one observation. These rows do not establish a general speedup.
