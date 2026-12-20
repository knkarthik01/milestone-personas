"""Exhaustive policy comparison. No model calls, owner decisions or state files."""
from itertools import product
from review import assess

ROLES = {"A": "cost", "B": "delivery", "C": "scope"}


def reviews(scores, flag):
    return {role: dict(score=s, block=i == 0 and flag == "block",
                       drift=i == 0 and flag == "drift", quote="sample",
                       finding="fixture", next="inspect")
            for i, (role, s) in enumerate(zip(ROLES, scores))}


def compare(flag, threshold=7):
    counts = [0, 0, 0, 0]
    for scores in product(range(1, 11), repeat=3):
        rs = reviews(scores, flag)
        held = bool(assess(ROLES, "sample", rs))
        assert held == (min(scores) < 7 or flag != "none")
        rules = [sum(scores) >= threshold * 3,
                 sum(s >= threshold for s in scores) >= 2,
                 min(scores) >= threshold,
                 not held if threshold == 7 else min(scores) >= threshold and flag == "none"]
        counts = [v + int(r) for v, r in zip(counts, rules)]
    return counts


if __name__ == "__main__":
    print("threshold flag mean majority minimum minimum_with_flags")
    for t in (6, 7, 8):
        for f in ("none", "block", "drift"):
            print(t, f, *compare(f, t))
    print("Only threshold 7 uses the shipped gate. Other thresholds are counterfactual.")
