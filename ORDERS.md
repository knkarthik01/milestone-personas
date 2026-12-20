# Is that really a duplicate?

[Watch the narrated walkthrough](https://github.com/knkarthik01/milestone-personas/raw/refs/heads/main/order-review.mp4) · [Captions](order-review.srt)

A small shop imports a six-row order export. Flag repeated records and changed amounts without updating any order. The data is fictional. The Python output, five regression tests and three separately prompted AI reviews are real. The video reconstructs the terminal output with narration and scripted decisions. No human approval is claimed.

Run from this directory with Python 3.10 or later. No packages, model keys or network required.

~~~sh
python order_demo.py
~~~

To inspect each step separately run these commands.

~~~sh
python orders.py --baseline
python orders.py
python -m unittest -v test_orders
~~~

1. **Classify the export.** The intentionally flawed baseline uses customer and amount. It confuses two different $49 orders and misses the changed amount on A104. The first review blocks progress.
2. **Revise the same milestone.** Use order ID within this single store export. Compare each later row to the first occurrence. Keep A101 and A102 separate, mark the second A103 as REPEAT and route the changed A104 to manual review.
3. **Verify the fix.** Five checks cover distinct purchases, a repeated record, a changed amount, a changed customer and file preservation. The final checkpoint stays open.

The replay runs the checker and tests again. It checks the output before reusing the saved reviews in [order_reviews.json](order_reviews.json). The [review engine](review.py) validates the evidence quotes and applies its hold rules. Scores reflect the narrow fixture only. They say nothing about production accuracy. The reviewer agents evaluated the saved outputs after both versions were built.

For another local file, run python orders.py my-export.csv with the same three columns as [orders.csv](orders.csv). Use a single store, unique stable order IDs, one currency and nonnegative integer cents. FIRST means first occurrence in this file. Never refund, cancel or delete based on a flag alone. Keep actual customer exports out of Git.
