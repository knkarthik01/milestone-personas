import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import spark43 as b


class Reporting(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        swap = patch.object(b, "OUT", Path(temp.name))
        swap.start()
        self.addCleanup(swap.stop)
        env = patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""})
        env.start()
        self.addCleanup(env.stop)
        self.rows = [(mode,fork,case,i,t,"42") for mode,t in zip(b.MODES,[10,4,5])
                     for case in b.CASES for fork in range(3) for i in range(7)]

    def test_missing_trial(self):
        with self.assertRaises(ValueError):
            b.report(self.rows[:-1],False)

    def test_missing_mode(self):
        with self.assertRaises(ValueError):
            b.report([x for x in self.rows if x[0]!="rust"],False)

    def test_ratios(self):
        b.report(self.rows,False)
        self.assertIn("2.000x | 0.800x", (b.OUT/"report.md").read_text())

    def test_smoke_label(self):
        b.report([x for x in self.rows if x[1]==0 and x[3]<2],True)
        self.assertIn("Smoke test only", (b.OUT/"report.md").read_text())
