import unittest
from orders import SAMPLE, classify, read


class OrderChecks(unittest.TestCase):
    def test_equal_amount_distinct_orders(self):
        self.assertEqual(self.labels()[:2], ["FIRST", "FIRST"])

    def test_exact_repeat(self):
        self.assertEqual(self.labels()[2:4], ["FIRST", "REPEAT"])

    def test_changed_amount(self):
        self.assertEqual(self.labels()[4:], ["FIRST", "CONFLICT"])

    def test_changed_customer(self):
        rows = [("B1", "C1", 100), ("B1", "C2", 100)]
        self.assertEqual(list(classify(rows))[-1][-1], "CONFLICT")

    def test_preserve_all_rows(self):
        before = SAMPLE.read_bytes()
        self.assertEqual(len(self.labels()), 6)
        self.assertEqual(SAMPLE.read_bytes(), before)

    def labels(self):
        return [r[-1] for r in classify(read(SAMPLE))]
