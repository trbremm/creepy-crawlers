"""Audit motor choice in a frozen Seebug without sending scores into its tissue."""
import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
from .arbitration_live import grid
from .seebug_look import SEEDS, HERE, digest, fork, genome


def winner(row):
    return int(row[0] >= max(row[1:]))


def sensitivity(samples):
    flips = [0, 0, 0]
    misses = [0, 0]
    minimum = float('inf')
    for base, minus, plus, *tests in samples:
        minimum = min(minimum, abs(base[1]-max(base[2:])))
        slope = [(p-m)/.0002 for p,m in zip(plus[1:], minus[1:])]
        for j, (a,b) in enumerate([(minus, plus), tests[:2], tests[2:]]):
            flips[j] += (a[0]==0) != (b[0]==0)
        for j, (d, row) in enumerate(zip((-.01,.01,-.05,.05), tests)):
            expected = winner([v+d*g for v,g in zip(base[1:], slope)])
            misses[j//2] += expected != (row[0]==0)
    return dict(min_margin=minimum, flips=flips, linear_errors=misses)


def schedules(cases, data, donor):
    # Reuse actual forced opposite action at the same pose and fee only in scoring.
    live, _, opposite = data['trials']
    donor_cases, donor_live = donor
    plans = {k:set() for k in ('regular','exchange','never','always')}
    plans['always'].update(range(len(cases)))
    for fee in (.05,.6):
        ids = [i for i,w in enumerate(cases) if w['fee']==fee]
        count = sum(live[i][0] for i in ids)
        plans['regular'].update(ids[j*len(ids)//count] for j in range(count))
        other = [r[0] for w,r in zip(donor_cases,donor_live) if w['fee']==fee]
        plans['exchange'].update(sorted(ids,key=lambda i:-other[ids.index(i)])[:count])
    assert len(plans['regular'])==len(plans['exchange'])==sum(r[0] for r in live)
    assert all(a[0]!=b[0] for a,b in zip(live,opposite))
    return {k:round(sum((a if a[0]==(i in ids) else b)[2]
                        for i,(a,b) in enumerate(zip(live,opposite))),5)
            for k,ids in plans.items()}


def audit(root, body, seed, n):
    board=genome.grow(genome.write(body['gene'],seed,.1,True))
    states=json.loads((root/f'{seed}-{n}.json').read_bytes())
    exams=json.loads((root/f'live-{seed}-{n}.json').read_bytes())
    cases=grid(seed,False)
    orig=exams[0]['first']
    inputs=[[0,1+r['memory'][0],1+r['impression'],5*w['fee']] for w,r in zip(cases,orig)]
    assert all(a['field']==b['field'] for a,b in zip(orig,exams[1]['first']))
    donors=deepcopy(states)
    for i,donor in enumerate(donors):
        for row,src in zip(donor['weights'],states[1-i]['weights'],strict=True):
            row[0]=src[0]
    files=['pandora/arbitration.mjs','volumes/cajal_stop.mjs','volumes/voice.mjs']
    out=json.loads(subprocess.check_output(['node','--permission',
        *['--allow-fs-read='+f for f in files],files[0]],cwd=HERE,
        input=json.dumps(dict(board=board['pupil'],states=states+donors,inputs=inputs)).encode()))
    assert out[4] == [[0,0,0,0,0],[6,0,0,0,0]]
    records=[]
    for i,e in enumerate(exams):
        samples=out[i]['samples']
        for r,rows in zip(e['first'],samples,strict=True):
            assert rows[0]==[r['action'],*[r['loads'][j] for j in (0,4,5,6)]]
        a=[r['action']==0 for r in e['first']]
        b=[r['action']==0 for r in exams[1-i]['first']]
        sw=[x==0 for x in out[2+i]]
        row=dict(seed=seed,n=n,sham=bool(i),checkpoint=digest(states[i]),tie=out[4],
                 scores=e['scores'],cold=e['restart'],trace=digest(e),
                 different=sum(x!=y for x,y in zip(a,b)),
                 follow=sum(x!=y and z==y for x,y,z in zip(a,b,sw)),
                 other_changes=sum(x==y!=z for x,y,z in zip(a,b,sw)),
                 impulse=sensitivity(samples),boundary=out[i].get('boundary'))
        if n==128:
            archived=json.loads((HERE/'results/2026-12-18/2046-paid-look.json').read_bytes())
            assert row['checkpoint']==archived[SEEDS.index(seed)]['arms'][i]['checkpoint']
        if n==512:
            peer=SEEDS[(SEEDS.index(seed)+1)%len(SEEDS)]
            other=json.loads((root/f'live-{peer}-512.json').read_bytes())[i]
            row['loss']=schedules(cases,e,(grid(peer,bool(i)),other['trials'][0]))
        records.append(row)
    return records


if __name__=='__main__':
    body,_=fork()
    records=[row for n in (128,512) for s in SEEDS
             for row in audit(Path(sys.argv[1]),body,s,n)]
    print(json.dumps(records,indent=2,allow_nan=False))
