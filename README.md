# Milestone Personas

**Your AI agent says a Spark query ran 6.38× faster. Would you sign off on the change?**

The number is real. It covers one workload against stock Spark. Before committing engineering time, check what changed, which comparison matters and what got worse.

**[Watch the 92-second experiment](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/spark43-review.mp4)** · [Captions](spark43-review.srt)

## One result that changes the decision

On long ASCII strings, Rust took 84.30 ms versus 537.87 ms for stock Spark. Compare it with optimized Java at 91.65 ms and the time saving shrinks to **8.0%**. Two of four workloads ran slower with the Rust build than with stock Spark.

[**Try the sign-off exercise ↓**](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/spark-signoff.html)

Download the HTML file and open it in a browser. Choose **Long ASCII only**, keep the **10%** target and switch from stock Spark to optimized Java. Decide whether to fund a shadow trial. Save your reasoning locally. No installation, account or API key required.

The exercise uses 252 measured timings on synthetic inputs from one machine. The decision and thresholds are illustrative. [Inspect the experiment and its limits](SPARK43.md).

## What does the tool do?

Keep the original goal visible. Ask reviewers to challenge specific assumptions. Verify what can be checked in code. Leave the decision and its rationale with a person.

In [120 simulated decisions](study/README.md), adding a rule to three Qwen 7B reviewers reduced wrong approvals from 31 to 11. A simpler direct review with the same rule did better in an exploratory check. Whether this saves people time or effort is still an open question.

[Use it on your project](GUIDE.md#bring-your-own-project) · [Review checklist](ROUNDTABLE.md#take-home-checklist) · [Human pilot](PILOT.md) · [Working paper](Cognitive-Burden.pdf) · [Roadmap](ROADMAP.md)

Created by [Karthik Prabhakar](https://github.com/knkarthik01), Principal Solutions Architect working on Amazon EMR at AWS and a five-time AWS re:Invent speaker. This is an independent project. The views and experiments are the author's own.

[MIT license](LICENSE)
