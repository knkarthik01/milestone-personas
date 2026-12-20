"""Read-only order import checker. Python 3.10+."""
import argparse
import csv
from pathlib import Path

SAMPLE = Path(__file__).with_name("orders.csv")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f)
        if next(rows, []) != ["order_id", "customer", "amount_cents"]:
            raise ValueError("Expected order_id,customer,amount_cents")
        for line, (order, customer, cents) in enumerate(rows, 2):
            if not (order.strip() and customer.strip() and cents.isascii() and cents.isdigit()):
                raise ValueError(f"Invalid record {line}")
            yield order, customer, int(cents)


def classify(rows, baseline=False):
    seen = {}
    for order, customer, cents in rows:
        key = (customer, cents) if baseline else order
        detail = (customer, cents)
        if key not in seen:
            status = "FIRST"
            seen[key] = detail
        elif seen[key] == detail:
            status = "REPEAT"
        else:
            status = "CONFLICT"
        yield order, customer, cents, status


def check(rows, baseline=False):
    results = list(classify(rows, baseline))
    print("ROW   ORDER   CUSTOMER   AMOUNT    RESULT")
    for i, (order, customer, cents, status) in enumerate(results, 1):
        amount = f"{cents//100}.{cents%100:02d}"
        print(f"{i:<6}{order:<8}{customer:<11}{amount:<10}{status}")
    print(f"{len(results)} rows reported. No records changed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", default=SAMPLE)
    parser.add_argument("--baseline", action="store_true", help="Show the flawed demo rule")
    args = parser.parse_args()
    if args.baseline and args.file.resolve() != SAMPLE.resolve():
        parser.error("The flawed baseline is for the supplied fixture only")
    check(read(args.file), args.baseline)
