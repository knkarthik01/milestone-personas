"""Replay independent AI reviews against verified output. Decisions are scripted."""
import contextlib
import io
import re
import subprocess
import sys
from pathlib import Path

import orders
import review


def main():
    directory = Path(__file__).resolve().parent
    demo = review.load(directory / "order_reviews.json")
    state = review.start(demo["plan"])
    print("Order import | Recorded AI reviews | Scripted demo decisions")
    for i, row in enumerate(demo["rows"]):
        if i < 2:
            result = io.StringIO()
            with contextlib.redirect_stdout(result):
                orders.check(orders.read(orders.SAMPLE), baseline=(i == 0))
            actual = result.getvalue().strip()
        else:
            process = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v",
                                      "test_orders"], cwd=directory, text=True,
                                     capture_output=True, check=True)
            actual = process.stderr.strip()

        def normalize(text):
            return re.sub(r"in \d+\.\d+s", "in <elapsed>s", text).replace(
                "test_orders.OrderChecks.", "test_orders.OrderChecks:").split()

        # Python versions may include the method name in parentheses.
        def comparable(text):
            return normalize(re.sub(r"\(test_orders.OrderChecks\.\w+\)",
                                    "(test_orders.OrderChecks)", text))

        if comparable(actual) != comparable(row["evidence"]):
            raise SystemExit("Output changed. Request fresh reviews before replay.")
        review.submit(state, row["evidence"], "Recorded AI reviews",
                      lambda context: row["reviews"][context["role"]])
        h = state["history"][-1]
        print("\n" + actual)
        print("\n" + state["plan"]["steps"][state["i"]]["title"])
        for name, r in h["reviews"].items():
            print(f'{name:<18} {r["score"]:>2}/10   {r["finding"]}')
        if i == 0:
            print("HOLD   | Demo choice: revise the matching rule")
            review.decide(state, "revise", "Use order ID first.")
        elif i == 1:
            print("READY  | Demo choice: proceed to testing")
            review.decide(state, "approve", "Check all five regression cases.")
        else:
            print("READY  | Waiting for human review. No automatic action.")


if __name__ == "__main__":
    main()
