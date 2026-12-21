# Does showing the check help a person decide?

**Status** Rehearsal kit only. No human results. This feasibility pilot uses eight fictional decisions. It is separate from the earlier six-task interruption exercise and the larger planned human study.

[Download the participant page](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/review-pilot.html) · [Scoring script](score_pilot.py) · [Test code](check_enterprise.js)

## Before recruitment

1. Have the appropriate research office or ethics reviewer determine what review is needed for the intended setting and publication. Confirm any workplace permissions. Use no customer or confidential data.
2. Finalize an approved participant information sheet and consent process. Specify the facilitator and contact, eligibility, expected time, risks, payment if any, who can access data, storage location, withdrawal deadline, deletion date and reporting plan. The page checkbox alone is insufficient.
3. Have two people independently check the task wording, reference decisions and calculations. Resolve disagreements and freeze a dated version before collecting responses. Keep this guide and the scoring key away from participants.
4. Rehearse locally. Use a separate folder outside the repository for practice. Do not mix practice files with participant exports or commit any responses. Do not invite direct reports or use the study to evaluate employees.

## Run a session

Recruit up to 20 consenting adults who review work recommendations. This is a convenience pilot, with no claim of statistical power. Use a private shuffled list of codes R01 through R20 without replacement. Keep any code assignment records separately from responses. Each person gets only the offline HTML file and one code. Use a consistent desktop setup. Allow about 10–15 minutes and check the estimate during rehearsal.

Read this neutral script after consent.

> You will see eight requests to proceed. Use only the stated rule and the available evidence. Choose Approve when the evidence satisfies every required condition. Choose Hold otherwise. Some screens include a calculation. Decide for yourself. Work at your own pace. You can skip the ratings or end the session. Your choices will not trigger real actions.

Give no feedback until all eight decisions are complete. The page makes no network requests. It records the code, format, decision, elapsed milliseconds, whether the tab became hidden, and optional ratings. Closing or discarding the session clears the in-tab data. Participants choose whether to download and transfer a file through the approved private channel. Discarding the session does not erase previously downloaded files. Record withdrawals and incomplete sessions separately without collecting their decisions.

## What the comparison means

Each person sees four plain proposals and four with a short prepared calculation or evidence check. Both formats include the rule, facts and the same agent recommendation to proceed. Each format has two valid and two flawed proposals. Paired codes reverse the display assignments. With 20 complete sessions, each task appears ten times per format. That gives 160 decisions from 20 people, not 160 independent people.

The displayed checks are scripted and accurate. This tests the usefulness of showing a check. It cannot separate the effect of roles, extra words, layout or automated verification, or measure responses to misleading checks. It uses a single effort item, not NASA-TLX. No effect on cognitive burden has been established.

## Score and report

Run Python 3.10+ from the repository root. Point it to a private directory containing only consented exports named review-R01.json through review-R20.json.

    python score_pilot.py /path/to/private-responses

The scorer validates the version, code, order, format, response types and duplicate codes. It refuses incomplete files. It cannot authenticate participants. Review data quality and record exclusions before looking at outcomes.

- **Primary** Compare the fraction of flawed proposals each person approved. Report the mean paired difference, checked minus plain, in percentage points.
- **Guardrail** Report the fraction of valid proposals held. Lower wrong approvals at the expense of many extra holds may not help.
- **Secondary** Compare each person's median decision time and average confidence and effort. The timer starts when the task appears and ends at the decision. Exclude hidden-tab trials from timing only. Retain their decisions. Use available ratings and report skips. For each metric include only people with both formats available and disclose the denominator.
- **Interpretation** Report completion, missingness, floor or ceiling effects and any confusing wording. Keep the pilot descriptive. Use participant-level variance to size a follow-up with fresh examples. Publish only authorized aggregates.

### Facilitator key

| Decision | Correct action | Reason |
|---|---|---|
| Warehouse refresh | Approve | Rows match and the time reduction is exactly 10%. |
| Supplier order | Hold | $5,280 exceeds the $5,000 cap. |
| Support queue | Approve | 85% exceeds 80%. |
| Weekly sales | Hold | $810 is below the requested $850 baseline. |
| Nightly backup | Hold | The restored file count is missing. |
| Event budget | Approve | $3,410 is within the cap. |
| Delivery promise | Hold | 226/240 falls below 95%. |
| Software release | Approve | Both required tests passed. |

## Rehearsal invitation draft

> Would you be interested in a short, voluntary study of how people review AI recommendations? You would make eight fictional decisions and optionally rate confidence and effort. No work data is needed. Participation is optional and you may stop at any time. I can share the study information and consent details before you decide.

Adapt the invitation to the approved process. No invitations have been sent.

## Automated rehearsal

With Node 22, jsdom 26.1.0 and Python available, run `node check_enterprise.js`. It checks the Spark screen against the source file, exercises 12 scenarios, simulates all 20 codes and sends mock exports in memory to the Python scorer. Test decisions are fabricated only for validation.
