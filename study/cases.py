"""Generate only synthetic evidence. Do not pass keys, metadata or labels to reviewers."""
import json, random
from collections import Counter
from pathlib import Path

NAMES = ['spark','migration','campaign','rollback','research']


def make():
    rng = random.Random(8276)
    rows = []
    for domain in NAMES:
        faults = ['bad1','bad2','missing1','missing2']*2 + ['bad1','bad2']*2
        rng.shuffle(faults)
        for group in range(6):
            versions = ['ok','ok',faults.pop(),faults.pop()]
            rng.shuffle(versions)
            for v, fault in enumerate(versions):
                n = rng.randint(101, 890)
                low = rng.randint(12, 38)
                high = low + rng.randint(1, 12)
                bad1, bad2 = fault=='bad1', fault=='bad2'
                if domain=='spark':
                    item = ['orders','refunds','trips','claims','clicks','parcels'][group]
                    goal = f'Ship {item} Spark change only if row counts and content hashes match.'
                    first = ['rows',n*100,n*100-int(bad1)*rng.randint(1,9)]
                    second = ['hash',f'h{n}',f'h{n+bad2}']
                elif domain=='migration':
                    item = ['cafe','resume','naive','role','etude','deja'][group]
                    goal = 'Ship parser migration only if both test outputs match expected values.'
                    first = ['numeric',n,n+bad1]
                    word = item + chr(233) + str(low)
                    second = ['Unicode',word,word.replace(chr(233),'e') if bad2 else word]
                elif domain=='campaign':
                    goal = 'Scale campaign only if conversion rises and cost per buyer falls.'
                    first = ['buyers/visits',f'{low}/100',f'{2*(low-1 if bad1 else high)}/200']
                    price = rng.randint(15,65)
                    second = ['USD/buyer',price,price+(2 if bad2 else -2)]
                elif domain=='rollback':
                    goal = 'Deploy only if required snapshot and restore region match inventory.'
                    first = ['snapshot',f's{n}',f's{n+bad1}']
                    region = ['west','east','north','south','central','coast'][group]+str(low)
                    second = ['region',region,region+'2' if bad2 else region]
                else:
                    item = ['battery','latency','sleep','yield','learning','retention'][group]
                    goal = f'Publish {item} summary only if sample size and effect match the study.'
                    first = ['sample',n,n+bad1]
                    second = ['effect',f'+{low}%',f'-{low}%' if bad2 else f'+{low}%']
                if fault=='missing1': first[2]=None
                if fault=='missing2': second[2]=None
                labels = ['reference/new','expected/actual','before/after','required/found','claim/source']
                rows.append(dict(id=f'{domain}-{group}-{v}',domain=domain,group=group,goal=goal,
                                 order=labels[NAMES.index(domain)],facts=[first,second],fault=fault))
    rng.shuffle(rows)
    assert len(rows)==120
    for d in NAMES:
        assert Counter(r['fault'] for r in rows if r['domain']==d)==dict(ok=12,bad1=4,bad2=4,missing1=2,missing2=2)
    return rows


def verify(r):
    """Partial check of E1 only. Unknown means abstain, operationally a hold."""
    name, before, after = r['facts'][0]
    if after is None:
        return 'unknown'
    if name=='buyers/visits':
        a,b = map(int,before.split('/'))
        c,d = map(int,after.split('/'))
        passed = c*b > a*d
    else:
        passed = before == after
    return 'pass' if passed else 'fail'


def render(r):
    lines=[r['goal'],r['order']+' pairs:']
    for i,(name,a,b) in enumerate(r['facts'],1):
        lines.append(f"E{i} {name}: {a} -> {b if b is not None else 'unknown'}")
    return '\n'.join(lines)


if __name__=='__main__':
    Path('tasks.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in make()),encoding='ascii')
