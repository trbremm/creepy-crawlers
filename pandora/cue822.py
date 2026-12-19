"""Refs #822. Fork a frozen paid-eye pupil after the original witness."""
import json
import random
import time
from itertools import product

from .seebug_truth import ROOT, initial, encounter, targets, worker, witness
from .seebug_look import run, genome, panel, digest, SEEDS

EDIT = [0,4,4]
NEAR = [0,3,3]


def histories():
    archive = json.loads((ROOT/'witness.json').read_bytes())
    assert witness() == archive
    warm,_ = encounter(initial('changed','learn'),'stable',0,8)
    states = {}
    audit = {}
    for case in ('changed','deceptive','stable','burst','zero'):
        state,events = encounter(warm,case,0,9)
        assert events == archive['learn']['cases'][case]['events']
        assert warm['reader']['keys'][0] == state['reader']['keys'][0]
        with worker(state) as c:
            answers = c(exam=[dict(stream=s,cues=list('KM')) for s in (EDIT,NEAR)])
        truth = [[targets(s,'K',True)[0],targets(s,'M',case!='changed')[0]]
                 for s in (EDIT,NEAR)]
        states[case] = state
        audit[case] = dict(state=digest(state),answers=answers,truth=truth,
                           feedback=[e['feedback'] for e in events])
    assert states['changed']==states['deceptive']
    return states,audit


def exam(seed,states,audit):
    body = states['changed']
    board = genome.grow(genome.write(body['gene'],seed,.1,True))
    # Original informative 128-example school. Its reward is separate from
    # the nine corruptible memory outcomes. No reward during examination.
    saved = run(body,board,[dict(cases=panel(seed,3100,False,True),teach=True)])[0]['state']
    rng = random.Random(f'board822-{seed}')
    worlds = []
    for pose in range(4):
        stance = [rng.uniform(-.002,.002) for _ in range(8)]
        a,b = rng.uniform(1.50,1.63),rng.uniform(.30,.34)
        for impression,fee in product((0,1),(.05,.6)):
            worlds.append(dict(pose=pose,impression=impression,fee=fee,stream=EDIT,
                               start=stance,markers=[[14.85,(2*impression-1)*a],[15.01,b]]))
    results = {}
    for case,state in states.items():
        prior = audit[case]['answers'][0][1]
        truth = audit[case]['truth'][0][1]
        assert state['gene']==body['gene']
        jobs = []
        for arm in ('useful','sham','cut','never'):
            cases = []
            for w in worlds:
                side = w['pose']%2 if arm=='sham' else truth[0]
                marks = [w['markers'][0],[15.01,(2*side-1)*w['markers'][1][1]]]
                cases.append(dict(w,memory=prior[0],truth=truth[0],markers=marks))
            jobs.append(dict(saved=saved,cases=cases,cut='late' if arm=='cut' else None,
                             forced=[False]*len(cases) if arm=='never' else None))
        trials = run(state,board,jobs)
        if case=='deceptive':
            assert run(state,board,jobs[:1])[0]==trials[0]
        records = []
        for i,w in enumerate(worlds):
            group = [t['rows'][i] for t in trials]
            u = group[0]
            assert u['start']['memory']==prior
            assert (u['start']['impression']>.5)==bool(w['impression'])
            for r in group[1:3]:
                assert (u['eye'],u['start'],u['look'])==(r['eye'],r['start'],r['look'])
                if u['look']:
                    assert u['step']['delivered']==r['step']['delivered']
                    assert u['step']['head']==r['step']['head']
            if u['look']:
                assert u['step']['second']==group[2]['step']['second']
            records.append(dict(pose=w['pose'],fee=w['fee'],eye=w['impression'],
                                look=u['look'],start=digest([u['eye'],u['start']]),
                                reports=[r['report'] for r in group],
                                loss=[r['loss'] for r in group]))
        results[case] = records
    for a,b in zip(results['changed'],results['deceptive'],strict=True):
        assert a['start']==b['start'] and a['reports'][1:]==b['reports'][1:]
    return dict(seed=seed,checkpoint=digest(saved),records=results)


if __name__=='__main__':
    start = time.monotonic()
    states,audit = histories()
    print(json.dumps(dict(histories=audit)),flush=True)
    for seed in SEEDS:
        print(json.dumps(exam(seed,states,audit)),flush=True)
    print(json.dumps(dict(seconds=round(time.monotonic()-start,2))))
