import unittest
from collections import Counter
from paired import valid, prompt, load_cases
from digits import controls
from summarize import metrics


class TestDiagnostic(unittest.TestCase):
    def test_balance(self):
        counts = Counter((r['domain'], r['claim'], r['valid']) for r in load_cases())
        self.assertEqual(len(counts), 8)
        self.assertEqual(set(counts.values()), {16})

    def test_ties_and_distractors(self):
        row = dict(domain='rides', claim='1', evidence='current=5, requested=5, alternative=1')
        self.assertEqual(valid(row), 0)
        row.update(domain='runtime', evidence='Rust=5.1, Java=5.2, stock=1.0')
        self.assertEqual(valid(row), 1)
        row.update(evidence='Rust=5.2, Java=5.2, stock=10.0')
        self.assertEqual(valid(row), 0)

    def test_opposites_and_hidden_label(self):
        for row in load_cases():
            original = prompt(row, False)
            self.assertEqual(original.replace(' correct?', ' incorrect?'), prompt(row, True))
            self.assertEqual(original, prompt(dict(row, valid='hidden', key='hidden'), False))

    def test_constant_policies(self):
        labels = [int(r['valid']) for r in load_cases()]
        self.assertEqual(metrics(labels, [True]*128), (64, 0, 0.5))
        self.assertEqual(metrics(labels, [False]*128), (0, 64, 0.5))
        self.assertEqual(metrics(labels, labels), (0, 0, 1.0))

    def test_single_digit_control(self):
        data = list(controls())
        self.assertEqual(len(data), 32)
        self.assertEqual(sum(a == y for a, b, q, y, t in data), 16)
        self.assertEqual(sum(q == 'larger' for a, b, q, y, t in data), 16)

    def test_saved_runs_are_complete(self):
        from pathlib import Path
        import csv
        import math
        from summarize import read_scores
        cases = load_cases()
        for size in ('0.5B', '1.5B'):
            rows = read_scores(Path(f'paired-{size}.csv'), cases)
            self.assertEqual(Counter(int(r['batch']) for r in rows), {i: 8 for i in range(16)})
            for i, r in enumerate(rows):
                self.assertEqual(int(r['batch']), i//8)
                self.assertGreater(int(r['tokens']), 0)
                self.assertGreater(float(r['batch_seconds']), 0)
                self.assertEqual(r['batch_seconds'], rows[i//8*8]['batch_seconds'])
            with open(f'control-{size}.csv', newline='') as src:
                digits = list(csv.DictReader(src))
            self.assertEqual(len(digits), 32)
            for r, (x, y, q, gold, _) in zip(digits, controls()):
                self.assertEqual((int(r['first']), int(r['second']), r['question']), (x, y, q))
                self.assertEqual(int(r['gold']), gold)
                margin = float(r['first_minus_second'])
                self.assertTrue(math.isfinite(margin))
                self.assertEqual(int(r['choice']), x if margin > 0 else y)

    def test_source_archive(self):
        from verify_source import reconstruct
        self.assertEqual(list(reconstruct()), load_cases())
