"""Run python -m pandora.breadth_phase [11 29 47]."""
import json
import subprocess
import sys
from mendel import cajal, curved_inquiry
from .cajal_school import ROOT, WORKER, SEEDS, digest


def batch(board, jobs):
    curved_inquiry.validate(board)
    files = ['pandora/breadth_phase.mjs','volumes/curved_inquiry.mjs','volumes/voice.mjs']
    cmd = ['node','--permission', *['--allow-fs-read='+f for f in files],
           '--input-type=module','-e',WORKER.replace('pandora/cajal_school.mjs',files[0])]
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not out['attempts']
    for job, result in zip(jobs,out['results'],strict=True):
        if 'saved' in job and not job.get('lessons'):
            assert job['saved']==result['state']
    return out['results']


def score(rows, reverse, constant):
    assert len(rows)==128
    return dict(correct=sum(r==(i>>2)&1 for i,(_,r) in enumerate(rows)),
                useful=sum(a==(0 if constant else ((i>>1)&1)^reverse) for i,(a,_) in enumerate(rows)),
                switch_by_cue=[sum(row[0] for i,row in enumerate(rows) if (i>>1)&1==v)
                               for v in (0,1)],
                flips=sum(rows[i][0]!=rows[i+2][0] for i in range(128) if not i&2),
                choices=''.join(str(a) for a,_ in rows[:16]))


def school(seed):
    results={}
    for mode in ('pair','shared','parallel','direct','single'):
        board=curved_inquiry.grow(curved_inquiry.crossed(seed,mode))
        arms={mode:{}}
        if mode=='pair':
            arms.update(invert=dict(reverse=True),blind=dict(opts=dict(blindGrowth=True)),
                        mean=dict(opts=dict(blindGrowth=True,keepOpening=True)),
                        irrelevant=dict(constant=True))
        trained=batch(board,[dict(lessons=12000,**kw) for kw in arms.values()])
        for (arm,kw),trial in zip(arms.items(),trained):
            state=trial['state']
            rev=kw.get('reverse',False)
            exams=dict(live={},rotate=dict(offset=.37))
            if arm=='pair':
                exams.update(slip=dict(slip=3.141592653589793),cut1=dict(opts=dict(cutFirst=True)),
                             cut2=dict(opts=dict(cutSecond=True)),deep=dict(forced=0),
                             wide=dict(forced=1),revalue=dict(reverse=True))
                for j in range(1,8):
                    exams['step'+str(j)]=dict(slip=j*3.141592653589793/8)
            jobs=[dict(saved=state,constant=kw.get('constant',False),
                       **dict(dict(reverse=rev),**e)) for e in exams.values()]
            replies=batch(board,jobs)
            assert batch(board,jobs[:1])==replies[:1]
            results[arm]=dict(births=state['births'],state=digest(state),
                scores={key:score(r['rows'],job['reverse'],job['constant'])
                        for key,job,r in zip(exams,jobs,replies)})
    return dict(seed=seed,arms=results)


if __name__=='__main__':
    for seed in map(int,sys.argv[1:] or SEEDS):
        print(json.dumps(school(seed),allow_nan=False),flush=True)
