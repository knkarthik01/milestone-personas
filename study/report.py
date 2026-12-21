"""Regenerate tables using only the standard library, without loading weights."""
import csv,hashlib,json,math,random,statistics,sys
from collections import Counter
from pathlib import Path
from cases import NAMES,make,verify
from evaluate import policy,ROLES
from probe import probes

ARMS='ABMCDV'


def check_manifest():
    for line in Path('freeze.txt').read_text().splitlines():
        digest,name=line.split()
        # Git checkouts can translate LF to CRLF.
        data=Path(name).read_bytes().replace(b'\r\n',b'\n')
        assert digest.lower() in [hashlib.sha256(x).hexdigest() for x in
                                  [data,data[:-1]+b'\r\n',data.replace(b'\n',b'\r\n')]],name
    tasks=[json.loads(line) for line in Path('tasks.jsonl').read_text().splitlines()]
    assert tasks==make()
    return tasks


def read(name, tasks):
    data=[json.loads(line) for line in Path(name+'.jsonl').read_text().splitlines()]
    assert len(data)==len(tasks)==120
    for r,record in zip(tasks,data):
        assert r['id']==record['id']
        calls=record['calls']
        assert set(calls)==set(ROLES)
        for c in calls.values():
            assert len(c['scores'])==4 and all(math.isfinite(x) for x in c['scores'])
            assert 0<=c['cached']<c['tokens'] and c['seconds']>0
        assert policy(r,calls)==record['decisions']
    return data


def probability(rec, task):
    p={}
    for k,c in rec['calls'].items():
        scores=c['scores']
        w=[math.exp((x-max(scores))/.3) for x in scores]
        p[k]=w[0]/sum(w)
    b=p['step']
    c=b*p['operator']*p['analyst']
    v=float(verify(task)=='pass')
    return dict(A=p['direct'],B=b,M=b**3,C=c,D=c*v,V=v)


def boot(tasks,records,arm,base,ok):
    buckets={d:[[] for _ in range(6)] for d in NAMES}
    for task,rec in zip(tasks,records):
        if (task['fault']=='ok')!=ok:continue
        decision=rec['decisions']
        diff=(decision[arm]-decision[base])*(-1 if ok else 1)
        buckets[task['domain']][task['group']].append(diff)
    means=[[statistics.mean(group) for group in domain] for domain in buckets.values()]
    rng=random.Random(2217)
    dist=sorted(sum(rng.choice(domain) for domain in means for _ in range(6))*100/30 for _ in range(5000))
    center=sum(map(sum,means))*100/30
    return f'{center:+.1f} [{dist[125]:+.1f}, {dist[4874]:+.1f}]'


def rate(rows,arm):
    wrong=sum(x['decisions'][arm] for r,x in rows if r['fault']!='ok')
    held=sum(not x['decisions'][arm] for r,x in rows if r['fault']=='ok')
    return wrong,held


def report(name,tasks):
    data=read(name,tasks)
    joint=list(zip(tasks,data))
    expected=[probability(x,r) for r,x in joint]
    print('## '+{'llama':'Llama 3.2 3B Instruct','qwen':'Qwen2.5 7B Instruct'}[name]+'\n')
    print('| Policy | Wrong approvals /60 | Contradicted /40 | Missing /20 | Valid held /60 | Accuracy | Expected wrong / held |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for k in ARMS:
        wrong,held=rate(joint,k)
        missing=sum(x['decisions'][k] for r,x in joint if r['fault'].startswith('missing'))
        ew=sum(p[k] for r,p in zip(tasks,expected) if r['fault']!='ok')
        eh=sum(1-p[k] for r,p in zip(tasks,expected) if r['fault']=='ok')
        print(f'| {k} | {wrong} | {wrong-missing} | {missing} | {held} | {1-(wrong+held)/120:.1%} | {ew:.1f} / {eh:.1f} |')
    print('\nPaired changes in percentage points. Negative values mean fewer errors. Brackets show descriptive 95% bootstrap intervals.\n')
    print('| Contrast | Wrong approvals | Unnecessary holds |\n|---|---:|---:|')
    for k,b in [('D','A'),('C','M'),('D','V'),('D','C'),('B','A')]:
        print(f'| {k} minus {b} | {boot(tasks,data,k,b,False)} | {boot(tasks,data,k,b,True)} |')
    print('\nWrong approvals / valid holds per workflow. Each side has 12 opportunities.\n')
    print('| Domain | A | B | M | C | D | V |\n|---|---|---|---|---|---|---|')
    for d in NAMES:
        subset=[pair for pair in joint if pair[0]['domain']==d]
        print('| '+d+' | '+' | '.join('%d / %d'%rate(subset,k) for k in ARMS)+' |')
    latency=sorted(sum(c['seconds'] for c in x['calls'].values()) for x in data)
    calls=[c for x in data for c in x['calls'].values()]
    for rec in data:
        dec=rec['decisions']
        dec['AV']=dec['A'] and dec['V']
    fa,fh=rate(joint,'AV')
    print(f'\nExploratory direct review plus verifier (added after viewing results) had {fa}/60 wrong approvals and {fh}/60 valid holds, accuracy {1-(fa+fh)/120:.1%}.')
    print(f"\nAll four prompts per task together took {sum(latency):.1f} s of wall time inside scoring, median {statistics.median(latency):.2f} s, p95 {latency[113]:.2f} s. Process CPU time was {sum(x['cpu'] for x in data):.1f} s. Across 480 scores, {sum(c['tokens'] for c in calls):,} input tokens included {sum(c['cached'] for c in calls):,} reused tokens. No paid API calls.\n")


def diagnostic():
    with open('probe-q15.csv',newline='') as f: rows=list(csv.DictReader(f))
    expected={(r['domain'],r['key'],stage):'AB'[gold] for r,stage,text,gold in probes()}
    assert len(expected)==len(rows)==128
    for row in rows:
        assert expected.pop((row['domain'],row['key'],row['stage']))==row['expected']
        assert row['chosen']=='AB'[float(row['A_minus_B'])<0]
    for stage in ['select','compare','interpret','combined']:
        selected=[r for r in rows if r['stage']==stage]
        assert Counter(r['expected'] for r in selected)==dict(A=16,B=16)
        print(f"- {stage} {sum(r['chosen']==r['expected'] for r in selected)}/32")
    print()


if __name__=='__main__':
    tasks=check_manifest()
    print('# Review decisions on synthetic cases\n')
    print('[Design, policy key and limitations](README.md)\n')
    print('## Qwen2.5 1.5B development diagnostic\n')
    diagnostic()
    for name in (sys.argv[1:] or ['llama','qwen']): report(name,tasks)
