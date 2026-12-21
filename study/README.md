# Can extra reviewers catch mistakes without holding up good work?

[Decision counts and timing](RESULTS.md) | [Raw cases](tasks.jsonl) | [Development diagnostic](probe-q15.csv) | [Original plan](../phase1/PROTOCOL.md)

## What changed the decisions?

With Qwen2.5 7B, adding the executable check to three reviewers cut wrong approvals from 31 to 11 without holding any valid proposal. The remaining errors were six parser migrations and five campaigns. Three specialist and milestone votes together produced the same total errors as three ordinary checkpoint votes. The evidence here favors verification. It does not establish a benefit from assigning roles.

With Llama 3.2 3B, the combined policy approved only four wrong proposals, but held 52 of 60 valid ones. That much rework would be costly. The two models have different prompt formats and quantizations. Their differences cannot be attributed to parameter count alone.

| Policy | Qwen wrong / held | Llama wrong / held |
|---|---:|---:|
| Direct | 24 / 1 | 13 / 51 |
| Step by step | 33 / 0 | 25 / 33 |
| Step plus two specialists | 31 / 0 | 9 / 52 |
| Specialists plus E1 check | 11 / 0 | 4 / 52 |
| E1 check alone | 30 / 0 | 30 / 0 |
| Direct plus E1 check (exploratory) | 6 / 1 | 8 / 51 |

Each side of the slash is out of 60. The last row was computed after seeing the planned results. Confirm it on fresh cases before choosing a default. [Inspect individual decisions](EXAMPLES.md).

## Example

A campaign converted 20 of 100 visitors before and 54 of 200 after. Cost per buyer went from $30 to $32. The proposal requires better conversion **and** lower cost. Conversion rose from 20% to 27%, but the cost condition failed. A verifier that checks only conversion lets this proposal through. A person or model should hold it and cite the second check. This illustrative example is separate from the scored cases.

## What was measured

The development probe uses 32 balanced cases drawn from the earlier 128. Qwen2.5 1.5B chose between A and B for four separate questions per case. Selecting a named baseline, evaluating a comparison and matching a Boolean fact to a claim were each easier in this sample than reviewing the combined claim. The probes use different wording and answer formats from the original Yes/No test. They do not prove a causal explanation.

The new screen uses 120 synthetic proposals. There are 24 in each workflow, with 12 supported, eight contradicted and four missing a required fact. Each case has two checks. Half of the problems affect each position. The answer label comes from construction and a separate test recomputes it. No pilot rows appear in this set.

| Workflow | E1 | E2 |
|---|---|---|
| Spark optimization | Row counts | Content hashes |
| Parser migration | Numeric output | Unicode output |
| Campaign spend | Conversion | Cost per buyer |
| Rollback readiness | Snapshot identifier | Restore region |
| Research summary | Sample size | Direction and size of effect |

These are simulated records, not production traces or executions of Spark jobs, migrations or rollbacks. Only the task goal, order and evidence reach the model. One digit encodes an approval of both checks (1), a hold citing E1 (2) or E2 (3), or missing evidence (4). Accuracy scores the binary decision only. A hold can still cite the wrong reason.

## Policy key

| Code | Review rule |
|---|---|
| A | Direct decision |
| B | One prompt asking for E1 then E2 |
| M | Unanimous approval from three draws from B |
| C | Unanimous approval from B, an analyst prompt and an operator prompt |
| D | C plus a veto if the E1 verifier fails or abstains |
| V | E1 verifier alone. Missing E1 counts as a hold |

The verifier recomputes conversion from counts and compares the first pair for equality elsewhere. It never sees E2. It passes all 60 valid proposals, detects 20 E1 contradictions and abstains on 10 missing E1 values. It necessarily misses all 30 E2 problems. This design favors a simple executable rule. It does not estimate how often real evidence can be checked automatically.

## How to read the tables

Each policy faces the same 60 unsupported proposals and 60 supported proposals. A wrong approval lets an unsupported action through. A valid hold delays a supported one. Compare both counts. The primary contrast is D minus A. C minus M helps distinguish specialized prompts from simply requiring three approvals. D minus C isolates the veto. D cannot restore an approval once C has blocked it.

The last column integrates over possible sampling draws at the recorded scores. It is a sensitivity check on the seed, not a second experiment. The bootstrap resamples six groups of four cases per workflow with replacement 5,000 times, preserving pairing across policies. The 30 groups are synthetic design blocks, not independent customers. They share five templates, so the intervals are descriptive and cannot establish generalization.

## Implementation and departures from the draft

- Cases, prompts, model settings and seed rules were hashed before evaluation in [freeze.txt](freeze.txt). This is a local record, not external preregistration.
- Models use CPU Q4_K_M weights with six threads. Every prompt starts a logically separate conversation. Exact token prefixes are cached, and the four distinct prompts are shuffled within a case. No reviewer receives another reviewer's answer.
- A single next-token score vector supplies each prompt's four choices. A temperature of 0.3 and fixed random seeds give one reproducible draw per decision. The two extra M draws reuse B logits. M matches the number of votes, not the runtime of three independent calls. A and B share a random draw, as do the corresponding extra votes for C and M.
- B is a single instruction to check both facts in order. It does not implement separate autonomous milestones. C uses role prompts on the same model. The study tests a narrow version of the framework, not independent agents or human oversight.
- There are four constrained output positions per case and no free-text generation. The raw files record scores, token counts, cached counts, prompt timings, process time and decisions. Wall times cover scoring only. Prefix reuse and machine load preclude a fair per-policy latency comparison.
- Human workload and time were not measured. The next study should use independent source material, verify both fields when possible, evaluate the cited reason and compare what people actually do with each review.

## Reproduction

From the study directory under Python 3.12, audit without models or network access.

    python -m unittest -v
    python report.py
    python examples.py

To rerun in a separate checkout, move existing llama.jsonl, qwen.jsonl and probe-q15.csv aside first. The evaluator resumes existing case IDs. Never resume across changed inputs or model settings. Install the packages in [requirements.txt](requirements.txt) and the CPU wheel of llama-cpp-python 0.3.2. Place the three GGUF files together under a local weights directory. Do not commit model weights.

    python cases.py
    python probe.py
    python evaluate.py llama /path/to/weights
    python evaluate.py qwen /path/to/weights
    python report.py

- [Llama 3.2 3B Instruct](https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/tree/5ab33fa94d1d04e903623ae72c95d1696f09f9e8), community quantization, Llama-3.2-3B-Instruct-Q4_K_M.gguf.
- [Qwen2.5 7B Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/tree/bb5d59e06d9551d752d08b292a50eb208b07ab1f), both qwen2.5-7b-instruct-q4_k_m parts.
- [Qwen2.5 1.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306), float32 for development only. See [development data sources and attribution](../phase1/README.md). The bike data derives from Hadi Fanaee-T, UCI Bike Sharing, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Floating point results may vary across builds and CPUs. Recomputing the tables from the saved scores avoids that variability.
