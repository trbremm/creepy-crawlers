"""Frozen first-bit paid-look tests. Run python -B -m pandora.look_exam SEED."""
import json
import random
import sys
from .seebug_look import run, fork, genome, digest, panel, summary, SEEDS


def transfer(seed,sham):
    cases=[]
    for j in range(32):
        rng=random.Random(f'inquiry350-{seed}-{5100+j}')
        m=j&1
        for conflict in (0,1):
            truth=m^(conflict & ((j>>1)&1))
            side=(j>>2)&1 if sham else truth
            initial=m^conflict
            stance=[rng.uniform(-.002,.002) for _ in range(8)]
            marks=[[14.85,(2*initial-1)*rng.uniform(1.50,1.63)],
                   [15.01,(2*side-1)*rng.uniform(.30,.34)]]
            for price in (.05,.6):
                cases.append(dict(layout=5100+j,stream=[0,4,4] if m else [0,6,6],
                    memory=m,conflict=conflict,truth=truth,side=side,start=stance,
                    markers=marks,fee=price))
    random.Random(f'grid-{seed}').shuffle(cases)
    return cases


def record(seed,decay,neutral):
    body,_=fork()
    board=genome.grow(genome.write(body['gene'],seed,decay,neutral))
    lessons=[panel(seed,3100,s,True) for s in (False,True)]
    schools=run(body,board,[dict(cases=q,teach=True) for q in lessons])
    out=dict(seed=seed,body=digest(body),genome=digest(board),neutral=neutral,decay=decay,arms=[])
    for sham,training in enumerate(schools):
        s=training['state']
        cases=transfer(seed,sham)
        jobs=dict(live={},never=dict(forced=[False]*128),always=dict(forced=[True]*128),
                  cut=dict(cut='late'),stale=dict(cut='stale'),memory=dict(cut='memory'),
                  first=dict(cut='first'))
        # One frozen action value comparison per case. No updates on exam.
        exams=run(body,board,[dict(saved=s,cases=cases,**kw) for kw in jobs.values()])
        rows={k:v['rows'] for k,v in zip(jobs,exams)}
        replay=run(body,board,[dict(saved=s,cases=cases[:8])])[0]
        assert replay['rows']==rows['live'][:8]
        for i,w in enumerate(cases):
            r=rows['live'][i]
            assert r==rows['always' if r['look'] else 'never'][i]
            for arm in ('cut','stale'):
                z=rows[arm][i]
                assert z['look']==r['look'] and z['eye']==r['eye']
                if r['look']:
                    for key in ('delivered','head','second'):
                        assert r['step'][key]==z['step'][key]
            assert (r['start']['impression']>.5)==bool(w['memory']^w['conflict'])
        # Same stance, changed hidden side, same first retinal packet and decision.
        mirror=[dict(w,markers=[w['markers'][0],[15.01,-w['markers'][1][1]]]) for w in cases]
        other=run(body,board,[dict(saved=s,cases=mirror)])[0]['rows']
        assert all((a['eye'],a['start'])==(b['eye'],b['start']) for a,b in zip(rows['live'],other))
        full=rows['always']
        def short(t):
            return [t['prior'],int(t['look']),t['report'],t['loss']]
        out['arms'].append(dict(checkpoint=digest(s),train=digest(training['rows']),
            first=training['rows'][0],scores={k:summary(v,cases) for k,v in rows.items()},
            side_read=sum((r['step']['reply']['value']>.5)==bool(w['side']) for w,r in zip(cases,full)),
            mirror_flips=sum(a['report']!=b['report'] for a,b in zip(rows['live'],other)),
            corrective=sum(r['look'] and r['prior']!=w['truth']==r['report']
                           and z['report']!=r['report'] for w,r,z in zip(cases,rows['live'],rows['cut'])),
            traces=digest(rows),example=next((r for r,w in zip(rows['live'],cases)
                       if r['look'] and r['prior']!=r['report']==w['truth']),rows['live'][0]),
            paired=[[w['layout'],w['fee'],w['conflict'],w['truth'],w['side'],
                     *[short(rows[k][i]) for k in jobs]] for i,w in enumerate(cases)]))
    a,b=out['arms']
    assert a['first']['look']==b['first']['look']
    return out


if __name__=='__main__':
    print(json.dumps(record(int(sys.argv[1]),float(sys.argv[2]),bool(int(sys.argv[3]))),
                     allow_nan=False))
