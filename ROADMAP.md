# Milestone Personas roadmap

Can people catch more consequential errors in AI work without spending longer reviewing it? The primary outcome is the share of wrong proposals that people approve. Track unnecessary holds, review time and perceived workload separately. An agent that blocks everything fails the usefulness test.

The dates below are planning targets. Each phase ends when its evidence is available. [Current benchmark work](phase1/README.md) | [Working paper](Cognitive-Burden.pdf) | [Offline practice](handoff-practice.html)

## 1. Check the benchmark and compare models | Dec 21-27, 2026

Started Dec 20. The first Qwen 0.5B pilot rejected every proposal, including 64 valid ones.

- [x] Preserve the balanced 128-case pilot. Recompute each label independently from the requested comparison.
- [x] Add paired questions asking whether the same claim is correct and incorrect. Record both answers and compare with constant baselines.
- [x] Compare Qwen 0.5B and 1.5B on the [paired diagnostic and digit controls](phase1/RESULTS.md).
- [ ] Isolate number selection, arithmetic and claim interpretation, then evaluate Qwen 7B and Llama 3.2 3B as hardware and access allow. Add GPT and Claude once credentials and a spending limit are configured.
- [ ] Freeze prompts and scoring before evaluating at least 100 fresh tasks. Use new workloads or time windows. Keep related trials together and exclude development examples. Include obvious controls and missing evidence.
- [ ] Compare A direct review, B milestone checks, C milestone checks with analyst and operator reviews, and D the same reviews with executable verification. Also report the verifier alone. Record when an external rule effectively supplies the answer.
- [ ] Publish raw decisions, per-domain error rates with denominators, paired uncertainty intervals, disagreement, token counts, end-to-end latency, cost and a reproduction command.

**Exit criterion** A second person can reproduce the comparison and identify failures. Keep unresponsive models in the results, flag them and avoid attributing gains to personas when only the verifier works.

## 2. Build the review interface | Dec 28, 2026 - Jan 10, 2027

- [ ] Start with a Spark job that runs faster but drops records. Show the expected row count, observed count, cost and runtime next to the recommendation.
- [ ] Add code migration with a failed regression, campaign analysis with a misleading denominator, infrastructure changes without a rollback test and a research brief with an unsupported citation.
- [ ] Show milestone status, reviewer scores, evidence and disagreement. Let a person approve, request revision or reject with a reason. Record elapsed time locally and support an anonymized export.

**Exit criterion** A new user can finish a case in five minutes, explain the decision and inspect the underlying evidence.

## 3. Evaluate human oversight | Jan 11-24, 2027

- [ ] Check applicable ethics requirements before recruitment. Plan consent, withdrawal, anonymization and data retention. Use synthetic or public cases.
- [ ] Pilot usability first. Use pilot variance for sample sizing. A provisional exploratory target is 30-50 people.
- [ ] Randomize and counterbalance conditions with matched cases. Avoid showing a person the same answer twice. Compare direct summaries, milestones, roles and verified evidence at a similar reading length.
- [ ] Record wrong approvals, valid proposals held, median review time and NASA-TLX workload. Account for repeated decisions by the same person.

**Targets to test** Relative reductions of 25% in wrong approvals, 30% in time and 20% in workload versus direct review. Define an acceptable increase in unnecessary holds before collecting data. These are goals, not findings.

## 4. Revise the paper | Jan 25 - Feb 14, 2027

- [ ] Update the NeurIPS-format manuscript with related work, architecture, frozen protocols, results, uncertainty, failure cases and limitations.
- [ ] Separate constructed tests, model decisions and observed human outcomes. Retain negative results. Release a reproducible package without participant identifiers.
- [ ] Review authorship, permissions and venue requirements before a preprint or workshop submission.

**Exit criterion** Every numerical claim traces to an artifact. Claims about reduced cognitive burden require human evidence.

## 5. Release and gather feedback | February 2027 onward

- [ ] Tag a tested release with a five-minute quickstart, a three-minute demo, a technical article and a 15-minute talk.
- [ ] Invite early users to report a decision the tool changed, a check they skipped and a confusing step. Track repeat use separately from stars or downloads.
- [ ] Pursue independent speaking opportunities and turn recurring feedback into reproducible issues.

**Exit criterion** Document how someone outside the project used the tool and what changed as a result.
