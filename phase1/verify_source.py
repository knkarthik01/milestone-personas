"""Rebuild the frozen pilot in memory and verify every row."""
import csv
import io
import random
import zipfile
from paired import load_cases


def reconstruct():
    rng = random.Random(3312)
    with zipfile.ZipFile('../Cognitive-Burden-Benchmarks.zip') as z:
        source = z.read('bench/comparisons.csv').decode('utf-8-sig')
    rows = list(csv.DictReader(io.StringIO(source)))
    for domain in ('rides', 'runtime'):
        for truth in (True, False):
            pool = [r for r in rows if r['domain'] == domain and
                    r['source'] == 'requested' and r['gold'] == str(truth)]
            for i, r in enumerate(rng.sample(pool, 32)):
                yield dict(domain=domain, key=r['key'], evidence=r['evidence'],
                           claim=str(int(truth if i < 16 else not truth)),
                           valid=str(int(i < 16)))


if __name__ == '__main__':
    if list(reconstruct()) != load_cases():
        raise ValueError('Pilot does not match the source archive')
    print('All 128 cases reproduced from the archive.')
