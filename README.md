# Your AI agent says it’s done. Would you sign off?

An agent recommends a change because one Spark query ran **6.38× faster**. Before funding a trial, ask what it was measured against and which jobs got slower.

**[Watch the 92-second experiment](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/spark43-review.mp4)** · [Captions](spark43-review.srt)

## Change the baseline. Does your decision change?

On long ASCII strings, Rust took 84.30 ms versus 537.87 ms for stock Spark. Compare it with optimized Java at 91.65 ms and the time saving shrinks to **8.0%**. Two of four workloads ran slower with the Rust build than with stock Spark.

[**Try the sign-off exercise ↓**](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/spark-signoff.html)

Download the HTML file and open it in a browser. Choose **Long ASCII only**, keep the **10%** target and switch from stock Spark to optimized Java. Decide whether to fund a shadow trial. Save your reasoning locally. No installation, account or API key required.

The exercise uses 252 measured timings on synthetic inputs from one machine. The decision and thresholds are illustrative. [Inspect the experiment and its limits](SPARK43.md).

## What caught the mistakes?

In [120 simulated decisions](study/RESULTS.md), three Qwen 7B reviewers approved **31 of 60 unsupported proposals**. Adding an **executable check** cut that to **11 of 60**. Neither approach blocked any of the 60 valid proposals.

The code checked the first required fact and blocked approval if that fact failed or was missing. For example, it recomputed conversion from buyers and visitors. It could still miss a rise in cost per buyer.

Giving reviewers specialist roles produced the same total errors as three ordinary review votes on Qwen. A single review with the check made fewer mistakes in an [exploratory comparison](study/README.md). We haven’t measured whether people review faster or more accurately yet.

[Use it on your project](GUIDE.md#bring-your-own-project) · [Review checklist](ROUNDTABLE.md#take-home-checklist) · [Human pilot](PILOT.md) · [Working paper](Cognitive-Burden.pdf) · [Roadmap](ROADMAP.md)

Created by [Karthik Prabhakar](https://github.com/knkarthik01), who works on Amazon EMR at AWS and has spoken five times at AWS re:Invent. This is an independent project. The views and experiments are the author's own.

[MIT license](LICENSE)
