# Your AI agent says it’s done. What would you sign off on?

A 40-minute discussion with a 25-minute option for engineering, procurement and operations leaders. One facilitator can run it. Use the [offline Spark exercise](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/spark-signoff.html) and a show of hands. Collect no names or research data.

## 40-minute roundtable

**Outcome** Each attendee leaves with one approval decision, a check they could automate and a named role that can stop the action.

Before the session, open the Spark exercise offline. Start with long ASCII only, stock Spark and a 10% target. Keep the screen hidden until the first Spark vote. A second facilitator is optional.

| Minutes | Activity | Facilitation notes |
|---|---|---|
| 0–3 | Set the stakes | Ask for a show of hands. Who has approved AI-generated work without opening the source? Invite examples without customer or company details. |
| 3–8 | Vote twice on campaign spend | Buyers rose from 60 to 100. Double the budget? Reveal that visits rose from 1,000 to 2,000. Vote again. Conversion fell from 6% to 5%. What would you ask about cost? |
| 8–15 | Make the Spark decision | Offer a trial for a 6.38× speedup. Reveal the 10% target, switch to optimized Java and ask who changes their vote at 8% less time. Restore stock and include all four workloads. Two regress. |
| 15–21 | Test a purchase order in pairs | A supplier cuts unit price by 12% and doubles the minimum quantity. One person makes the case to buy. The other checks the invoice. At the new minimum, spend is 1.76 times the old minimum. Who can authorize it? |
| 21–26 | Challenge a unanimous recommendation | Three reviewers say yes. Would you proceed? In 60 unsupported Qwen cases, 31 slipped through three reviews and 11 passed after an executable check. Ask which second fact the check could miss. |
| 26–33 | Design a check in pairs | Pick an approval you own. Write down the action, source, comparison, failure threshold and person who can override a hold. Swap cards. Each partner adds a case that could pass the check and still be wrong. |
| 33–38 | Compare two proposals | Invite two pairs to share. For each, ask what happens when evidence is missing and what it costs to delay valid work. Use the purchase order if no one volunteers. |
| 38–40 | Close | Ask everyone to complete “Before I approve ___, I will check ___ against ___.” Leave the checklist on screen. |

**Facilitator notes** The [benchmark](study/RESULTS.md) used synthetic decisions with constrained answers. The Qwen result measures model decisions. It cannot tell us whether a person would make fewer mistakes. Avoid presenting the result as proof that assigning roles helps. The 40-minute schedule is a proposed format, not a confirmed booking.

## 25-minute version

| Minutes | Prompt | What to surface |
|---|---|---|
| 0–3 | A campaign went from 60 buyers to 100. Would you double its budget? | Ask for the one fact people need before voting. |
| 3–6 | Traffic went from 1,000 to 2,000. Vote again. | Conversion fell from 6% to 5%. Cost per buyer is still unknown. |
| 6–12 | A Spark query ran 6.38× faster. Would you fund a trial? | Switch the baseline to optimized Java, then include short strings. Ask who owns the rollout decision. |
| 12–17 | A supplier cuts unit price 12% but doubles the minimum order. Should the agent place it? | Buying the minimum now costs 76% more than buying the old minimum. Ask who can authorize the extra commitment. |
| 17–22 | Which check in your organization can run automatically? | Ask for a source record, a threshold and a person who can override the recommendation. |
| 22–25 | What will you change on Monday? | Each attendee names one decision and one check they can test. |

The marketing and procurement examples are fictional. The Spark timings are from one controlled run. The business decisions are hypothetical.

## Take-home checklist

1. Write down the action and who can authorize it.
2. State the goal and comparison before reading the recommendation.
3. Open the source evidence. Check the denominator, time window and missing facts.
4. Recompute what you can. Ask a reviewer what would make the proposal fail.
5. Approve a bounded next step, request a revision or stop. Record why and how to reverse the change.
6. Track both mistakes that slipped through and valid work that was held up.
