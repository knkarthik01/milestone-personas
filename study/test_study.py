import unittest
from collections import Counter
from fractions import Fraction
from cases import make,verify,render,NAMES
from evaluate import policy
from report import check_manifest,read,probability


def oracle(row):
    for index,(field,x,y) in enumerate(row['facts'],1):
        if y is None:
            return 'missing'+str(index)
        if field=='buyers/visits':
            good=Fraction(y)>Fraction(x)
        elif field=='USD/buyer':
            good=y<x
        else:
            good=x==y
        if not good:
            return 'bad'+str(index)
    return 'ok'


class TestStudy(unittest.TestCase):
    def test_manifest(self):
        cases=check_manifest()
        self.assertEqual(len(set(render(r) for r in cases)),120)
        self.assertEqual(len(set(r['id'] for r in cases)),120)

    def test_truth(self):
        for r in make():self.assertEqual(oracle(r),r['fault'])

    def test_balance(self):
        for name in NAMES:
            subset=[r for r in make() if r['domain']==name]
            self.assertEqual(Counter(r['fault'] for r in subset),dict(ok=12,bad1=4,bad2=4,missing1=2,missing2=2))
            for i in range(6):
                self.assertEqual(sum(r['group']==i and r['fault']=='ok' for r in subset),2)

    def test_hidden_labels(self):
        for r in make():
            self.assertEqual(render(r),render(dict(r,id='x',domain='x',group=99,fault='x')))
            self.assertEqual(verify(r),verify(dict(r,fault='other')))

    def test_verifier_scope(self):
        self.assertEqual(Counter(verify(r) for r in make()),{'pass':90,'unknown':10,'fail':20})
        for r in make():self.assertEqual(verify(r)=='pass',not r['fault'].endswith('1'))

    def test_veto(self):
        calls={k:dict(scores=[40,0,0,0]) for k in ('step','analyst','operator','direct')}
        for r in make():
            result=policy(r,calls)
            self.assertTrue(result['C'])
            self.assertEqual(result['D'],result['V'])

    def test_complete_scores(self):
        tasks=check_manifest()
        for name in ('llama','qwen'):
            for r,x in zip(tasks,read(name,tasks)):
                d=x['decisions']
                self.assertEqual(d['D'],d['C'] and d['V'])
                self.assertTrue(not d['C'] or d['B'])
                self.assertTrue(not d['M'] or d['B'])
                self.assertTrue(all(0<=p<=1 for p in probability(x,r).values()))
