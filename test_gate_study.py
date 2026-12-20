import unittest
from gate_study import ROLES, assess, compare, reviews


class GateStudy(unittest.TestCase):
    def test_all_profiles(self):
        for flag in ("none", "block", "drift"):
            self.assertEqual(compare(flag), [220, 352, 64, 64 if flag == "none" else 0])

    def test_bad_quote(self):
        with self.assertRaises(ValueError):
            assess(ROLES, "absent", reviews([10]*3, "none"))

    def test_true_quote_does_not_verify_claim(self):
        rs = reviews([10]*3, "none")
        rs["B"]["finding"] = "This unsupported conclusion passes validation."
        self.assertEqual(assess(ROLES, "sample", rs), [])
