"""Run python -m pandora.sensory_gland [11 29 47]."""
import json
import sys
from mendel import curved_inquiry as genome
from .breadth_phase import batch, SEEDS, digest


def measure(rows,active):
    # The tester alone knows which entrance benefits from a switch.
    return dict(correct=sum(r==((i>>2)&1) for i,(_,r) in enumerate(rows)),
                useful=sum(a==(((i>>1)&1) if 2*(i&1)==active else 0)
                           for i,(a,_) in enumerate(rows)),
                flips=[sum(rows[i][0]!=rows[i+2][0] for i in range(128)
                           if not i&2 and i%2==k) for k in (0,1)])


def cells(s):
    return [s['cells'][k] for k in (0,2)]


def study(seed):
    board=genome.grow(genome.sensitive(seed))
    active=0 if seed!=29 else 2
    arms=dict(local={}, instant=dict(instant=True), full=dict(gain=1),
              closed=dict(gain=0), half=dict(gain=.5), crossed=dict(cross=True))
    saved={}
    results=[]
    for phase in range(2):
        env=dict(active=active,stream=10007*phase)
        jobs=[dict(**env,saved=saved.get(k),lessons=12000,opts=v) for k,v in arms.items()]
        learned=batch(board,jobs)
        current={k:r['state'] for k,r in zip(arms,learned)}
        exams={k:dict(**env,saved=s,opts=arms[k]) for k,s in current.items()}
        for name,opts in [('mute',dict(gain=0)),('swap',dict(cross=True)),('raise',dict(gain=1))]:
            exams[name]=dict(**env,saved=current['local'],opts=opts)
        tests=batch(board,list(exams.values()))
        assert batch(board,[exams['local']])[0]==tests[0]
        scores={name:measure(r['rows'],active) for name,r in zip(exams,tests)}
        for name,s in current.items():
            prior=saved.get(name,{}).get('cells',[{}]*4)
            scores[name].update(births=len(s['births']),state=digest(s),
                gates=[int(c['open']) for c in cells(s)],
                transitions=[c['changes'][len(prior[k].get('changes',[])):]
                             for k,c in zip((0,2),cells(s))],
                exposure=[(c['exposure']-prior[k].get('exposure',0))/
                          (c['visits']-prior[k].get('visits',0)) for k,c in zip((0,2),cells(s))])
        results.append(dict(active=active,scores=scores))
        saved=current
        active=2-active
    return dict(seed=seed,stages=results)


if __name__=='__main__':
    for s in map(int,sys.argv[1:] or SEEDS):
        print(json.dumps(study(s),allow_nan=False),flush=True)
