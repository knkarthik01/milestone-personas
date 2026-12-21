# Milestone Personas roadmap

Can people catch more consequential errors in AI work without spending longer reviewing it? The primary outcome is the share of wrong proposals that people approve. Track unnecessary holds, review time and perceived workload separately. An agent that blocks everything fails the usefulness test.

The dates below are planning targets. Each phase ends when its evidence is available. [120-case comparison](study/README.md) | [Development pilot](phase1/README.md) | [Working paper](Cognitive-Burden.pdf) | [Offline practice](handoff-practice.html)

## 1. Check the benchmark and compare models | Dec 21-27, 2026

Started Dec 20. The first Qwen 0.5B pilot rejected every proposal, including 64 valid ones.

- [x] Preserve the balanced 128-case pilot. Recompute each label independently from the requested comparison.
- [x] Add paired questions asking whether the same claim is correct and incorrect. Record both answers and compare with constant baselines.
- [x] Compare Qwen 0.5B and 1.5B on the [paired diagnostic and digit controls](phase1/RESULTS.md).
- [x] Test baseline selection, arithmetic and claim interpretation on 32 development cases.
- [x] Score 120 fresh synthetic cases with Qwen2.5 7B and Llama 3.2 3B. Include missing evidence and four response-format checks per model.
- [x] Compare direct, stepwise, specialist and verified reviews with repeated votes and verification alone. Publish [raw decisions, timing and uncertainty](study/RESULTS.md).
- [ ] Confirm direct review plus verification on independent examples. Test executable checks for both fields and measure incorrect reasons. Add actual workflow executions and per-policy timing before drawing deployment conclusions.
- [ ] Independently reproduce the study. Add GPT and Claude once credentials and a spending limit are configured.

**Exit criterion** A second person can reproduce the comparison and identify failures. Keep unresponsive models in the results, flag them and avoid attributing gains to personas when only the verifier works.

## 1.5. Enterprise validation | In progress

- [x] Lead with a single decision and a [92-second narrated experiment](spark43-review.mp4). Preserve the previous technical documentation in the [guide](GUIDE.md).
- [x] Build an [offline Spark sign-off exercise](spark-signoff.html) from the recorded CSV. Compare stock and optimized Java across rollout scopes. Prepare [40- and 25-minute roundtable plans](ROUNDTABLE.md) and a take-home checklist.
- [x] Prepare the [20-person feasibility pilot](PILOT.md), validate all schedules and test the scorer with simulated decisions only.
- [ ] Ask [two or three external testers](FEEDBACK.md) to try the sign-off exercise. Track usability fixes separately from research outcomes. Quote only with specific permission.
- [ ] Obtain the appropriate review determination and consent materials before recruitment. Review the answer key independently. Then run the pilot and publish only authorized aggregates.
- [ ] Run a sanitized shadow workload using a representative distribution, with real output parity, cost per completed job and rollback evidence. The current local Spark microbenchmark does not cover this.
- [ ] Confirm direct review with verification on fresh cases and compare approved hosted models within a budget.
- [ ] Check applicable outside-speaking requirements before committing to a public appearance.

### January 2027 pilot targets

| Target | Deliverable |
|---|---|
| Jan 4–8 | Confirm review requirements, data handling and consent materials. Independently audit the key. |
| Jan 11–22 | If cleared, invite volunteers and run the eight-decision pilot. Keep demo testers separate from the participant pool. |
| Jan 25–29 | Audit exports and report completion, paired differences in wrong approvals and valid holds, decision time and effort. Report inconclusive results as such. |

These dates depend on review and recruitment. If delayed, present only the measured engineering and model results. Do not substitute informal reactions or simulated sessions for human outcomes.

**Exit criterion** A reviewer can reproduce a decision, distinguish observed and simulated evidence, and inspect the human pilot findings and remaining risks. Revisit the interface plan before Phase 2.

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
