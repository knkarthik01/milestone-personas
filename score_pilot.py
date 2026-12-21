"""Offline aggregate scoring for the eight-decision pilot. Python 3.10+."""
import json
import re
import sys
from pathlib import Path
from statistics import median, mean

VALID = {0,2,5,7}
ORDERS = [[0,1,2,3,4,5,6,7],[3,5,1,7,0,4,2,6],[6,2,7,1,5,3,0,4],[4,0,3,6,7,1,5,2],[2,7,4,0,1,6,3,5]]
CHECKS = [{0,1,5,6},{0,3,4,7},{1,2,4,5},{2,3,6,7},{0,2,4,6}]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(record):
    require(set(record)=={'version','id','rows'} and record['version']=='review-1','Unexpected export format')
    code=record['id']
    require(re.fullmatch(r'R(0[1-9]|1[0-9]|20)',code),'Unknown slot')
    pair,flip=divmod(int(code[1:])-1,2)
    order=ORDERS[pair%5][::1 if pair<5 else -1]
    require(len(record['rows'])==8,'Incomplete session')
    for idx,r in enumerate(record['rows']):
        require(set(r)=={'task','checked','approved','ms','blurred','confidence','effort'},'Unexpected fields')
        require(type(r['task']) is int and r['task']==order[idx],'Task mismatch')
        require(r['checked'] is (bool(flip) ^ (r['task'] in CHECKS[pair%5])),'Condition mismatch')
        require(all(type(r[k]) is bool for k in ('approved','blurred')),'Invalid response')
        require(type(r['ms']) is int and r['ms']>=0,'Invalid timing')
        require(all(r[k] is None or (type(r[k]) is int and 1<=r[k]<=5) for k in ('confidence','effort')),'Invalid rating')
    return code


def scores(rows):
    wrong=[r for r in rows if r['task'] not in VALID]
    valid=[r for r in rows if r['task'] in VALID]
    ratings=lambda k:[r[k] for r in rows if r[k] is not None]
    times=[r['ms']/1000 for r in rows if not r['blurred']]
    return {'wrong approvals (%)':100*mean(r['approved'] for r in wrong),
            'valid holds (%)':100*mean(not r['approved'] for r in valid),
            'accuracy (%)':100*mean(r['approved']==(r['task'] in VALID) for r in rows),
            'time (s)':median(times) if times else None,
            'confidence (1-5)':mean(ratings('confidence')) if ratings('confidence') else None,
            'effort (1-5)':mean(ratings('effort')) if ratings('effort') else None}


def summarize(records):
    codes=[validate(r) for r in records]
    require(len(codes)>0 and len(codes)==len(set(codes)),'Need unique completed session codes')
    print(f'{len(codes)}/20 completed sessions. Descriptive paired estimates only.')
    pairs=[[scores([r for r in rec['rows'] if r['checked']==flag]) for flag in (False,True)] for rec in records]
    print('Metric                       Plain    Checked   Difference   Paired n')
    for key in pairs[0][0]:
        observed=[(a[key],b[key]) for a,b in pairs if a[key] is not None and b[key] is not None]
        if not observed:
            print(key,'unavailable')
            continue
        a,b=map(mean,zip(*observed))
        print(f'{key:26} {a:7.2f} {b:10.2f} {b-a:+11.2f} {len(observed):8}')
    for condition in (False,True):
        rows=[r for rec in records for r in rec['rows'] if r['checked']==condition]
        print('Checked' if condition else 'Plain',len(rows),'decisions,',sum(r['blurred'] for r in rows),'timings excluded,',
              sum(r['effort'] is None for r in rows),'effort skips,',sum(r['confidence'] is None for r in rows),'confidence skips')


if __name__=='__main__':
    if len(sys.argv)!=2 or not Path(sys.argv[1]).is_dir():
        sys.exit('Pass a private directory of completed review-Rxx.json exports.')
    summarize([json.loads(p.read_text(encoding='utf-8-sig')) for p in sorted(Path(sys.argv[1]).glob('review-*.json'))])
