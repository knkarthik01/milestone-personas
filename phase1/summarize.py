"""Summarize complete paired runs. No model dependencies needed."""
import csv
import math
from pathlib import Path
from paired import load_cases, valid


def metrics(truth, decisions):
    assert len(truth) == len(decisions)
    false_approvals = sum(not y and d for y, d in zip(truth, decisions))
    false_holds = sum(y and not d for y, d in zip(truth, decisions))
    accuracy = 1 - (false_approvals + false_holds) / len(truth)
    return false_approvals, false_holds, accuracy


def read_scores(path, cases):
    with open(path, newline='') as source:
        scores = list(csv.DictReader(source))
    if len(scores) != len(cases):
        raise ValueError('Incomplete run')
    for row, case in zip(scores, cases):
        if any(row[k] != case[k] for k in ('domain', 'key', 'valid')):
            raise ValueError('Mismatched case or label')
        if not all(math.isfinite(float(row[k])) for k in ('correct_margin', 'incorrect_margin')):
            raise ValueError('Non-finite score')
    return scores


def report(path, cases):
    rows = read_scores(path, cases)
    seconds = sum({r['batch']: float(r['batch_seconds']) for r in rows}.values())
    print(f"## {path.stem} | {sum(int(r['tokens']) for r in rows):,} input tokens | {seconds:.1f} s forward time\n")
    print('| Domain | Decision rule | Wrong approvals | Unnecessary holds | Accuracy |')
    print('|---|---|---:|---:|---:|')
    for domain in ('all', 'rides', 'runtime'):
        subset = [r for r in rows if domain == 'all' or r['domain'] == domain]
        truth = [int(r['valid']) for r in subset]
        a = [float(r['correct_margin']) for r in subset]
        b = [float(r['incorrect_margin']) for r in subset]
        decisions = {'Yes to correct': [x > 0 for x in a],
                     'No to incorrect': [x <= 0 for x in b],
                     'Paired margin (exploratory)': [x > y for x, y in zip(a, b)]}
        for rule, preds in decisions.items():
            fa, fh, acc = metrics(truth, preds)
            print(f'| {domain} | {rule} | {fa}/{truth.count(0)} | {fh}/{truth.count(1)} | {acc:.1%} |')
        if domain == 'all':
            same = sum((x > 0) == (y > 0) for x, y in zip(a, b))
    print(f'\nSame literal answer to opposite questions on {same}/{len(rows)} cases.\n')


if __name__ == '__main__':
    cases = load_cases()
    print('# Paired prompt diagnostics\n')
    for path in sorted(Path('.').glob('paired-*.csv')):
        report(path, cases)

    from digits import controls
    print('## Single-digit controls\n')
    for path in sorted(Path('.').glob('control-*.csv')):
        with open(path, newline='') as src:
            scores = list(csv.DictReader(src))
        assert len(scores) == 32
        for r, (a, b, q, gold, _) in zip(scores, controls()):
            assert (int(r['first']), int(r['second']), r['question'], int(r['gold'])) == (a, b, q, gold)
            assert int(r['choice']) == (a if float(r['first_minus_second']) > 0 else b)
        correct = sum(r['gold'] == r['choice'] for r in scores)
        first = sum(r['first'] == r['choice'] for r in scores)
        print(f'- {path.stem} got {correct}/32 right and picked the first digit {first}/32 times.')
