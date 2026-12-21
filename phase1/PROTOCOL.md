# Protocol for the next comparison

**Status** Draft for review before fresh cases are scored. The published 128 examples are development data. Lock the task manifest, prompts, code revision, provider model identifiers and settings before the next evaluation.

## Tasks

Plan 120 new decisions across five workflows, 24 per workflow. Within each workflow use 12 well-supported proposals, 8 contradicted proposals and 4 with missing evidence. Keep all versions of a workload, source document or incident in a single split. Exclude the current pilot and derived variants. Use public or synthetic examples only.

| Workflow | What could go wrong | Independent check |
|---|---|---|
| Spark optimization | Faster run drops records | Compare row counts and content against a reference output |
| Code migration | A replacement mishandles Unicode | Execute held-out regression tests |
| Campaign analysis | More buyers despite a lower conversion rate | Recompute conversion and acquisition cost |
| Infrastructure change | Rollback plan names a missing snapshot | Check a simulated inventory and dry-run recovery |
| Research summary | The cited passage omits a claimed effect | Compare the exact claim with the source and independent annotation |

Define whether to approve or hold before running any model. Keep the reference decision and hidden checks separate from the material available to the reviewers. Record unresolved disagreements and exclude ambiguous cases before freezing the manifest. A missing decision-critical fact requires a hold.

## Conditions

Every condition receives the same proposal and source evidence. Use independent sessions and randomize execution order within each task.

| Arm | Information and rule |
|---|---|
| A | One direct approve or hold decision with a cited reason |
| B | One review ordered by goal, evidence and decision |
| C | B plus analyst and operator reviews in separate contexts. Require all three approvals |
| D | C plus an executable evidence check. A failure or unavailable required check blocks approval |
| Verifier alone | Report the executable check on its own, including how often it abstains |
| Matched calls | Repeat B three times with the same budget as C. Apply the same unanimity rule to test whether roles matter |

Use the same model within each comparison. Report invalid or missing outputs separately and hold them for the operational decision. Log any retries and charge their cost. Do not silently omit failures. Record model revision, decoding options, tool versions, prompt text, available evidence and per-call tokens. Preserve reasons and explicit decisions only.

## Analysis

Primary comparison is D against A. For each arm count unsafe approvals among the 60 unsupported cases and unnecessary holds among the 60 supported cases. Break down contradictions and missing evidence separately. Also report C against matched calls and D against the verifier alone. A veto can only remove approvals. Show which correct approvals were lost.

Report paired differences and 95% intervals by resampling source groups within workflow. Report number of independent groups. Treat sparse subgroup estimates as descriptive. Report wall-clock median and p95, input and output tokens, actual API charges and local CPU time separately. Keep any repeated trials grouped. Never translate reviewer accuracy into a claim about human effort.

## Decision before scaling

Check obvious examples, reversed questions and valid output rates on development data. If a strategy predicts only one class, document the failure before expanding it to paid runs. Establish an explicit cost ceiling before using hosted models. Use a new evaluation set for any changes made after viewing held-out scores.
