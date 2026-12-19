"""Run as python -m pandora.symphony_study SEED. All fixtures synthetic."""
import sys
import json
import math
from statistics import mean
from .symphony import grow, worker, life, summary, motor, NAMES, Arena


def forecasts(rows,probes):
    data={}
    for j,h in enumerate((1,3,6)):
        carry=[]
        learned=[]
        for t in range(72,len(rows)):
            v=rows[t][1]['velocity']
            p=v['expected'][j]
            earlier=rows[t-h][1]['velocity']
            assert earlier['forecasts'][j]==p
            carry.append(math.dist(v['measured'],earlier['measured'])**2)
            learned.append(math.dist(v['measured'],p)**2)
        data[str(h)]=[round(math.sqrt(mean(a)),6) for a in (carry,learned)]
    for name in ('forecast','hold'):
        pairs=[]
        for t,shadow in probes.items():
            v=rows[t][1]['velocity']
            p=v['expected'][0] if name=='forecast' else rows[t-1][0]['velocity']
            pairs.append([math.dist(s['velocity'],p) for s in (rows[t][0],shadow)])
        data[name]=dict(larger=sum(b>a for a,b in pairs),count=len(pairs),
                        auc=round(mean((b>a)+.5*(a==b) for _,b in pairs for a,_ in pairs),4))
    return data


def forks(run,state,rows,probes):
    tape=rows[-20:]
    def replay(cut=None,shove=False):
        run(reset=True,state=state,cut=cut or {})
        return [run(sample=probes[max(probes)] if shove and t==max(probes) else s)
                for t,(s,c,h) in enumerate(tape,len(rows)-20)]
    base=replay()
    assert base==[c for s,c,h in tape], 'restart mismatch'
    def difference(other):
        def code(c):
            return motor(c,200,0,0,cap=255)[:2]
        return dict(motors=sum(code(a)!=code(b) for a,b in zip(base,other)),
                    lamps=sum(a['ink']['rgb']!=b['ink']['rgb'] for a,b in zip(base,other)),
                    maxMix=round(max(abs(a['mix'][k]-b['mix'][k])
                                     for a,b in zip(base,other) for k in a['mix']),8))
    changes={k:difference(replay({k:True})) for k in
             ('meanOnly','contrastOnly','unplug','flat','root','localOnly','deafferent','join')}
    changes['kick']=difference(replay(shove=True))
    gap=run(sample=dict(tape[-1][0],reconnected=True))
    assert gap['velocity']['expected']==[None]*3
    return changes


def study(seed):
    config=grow()
    def report(name,rs,extra=None):
        for i,rows in enumerate(rs):
            print(json.dumps(dict(seed=seed,body=NAMES[i],variant=name,**summary(rows),
                                  **(extra[i] if extra else {})),sort_keys=True),flush=True)
    with worker(config) as call:
        frames=240
        states,probes=[None,None],[{},{}]
        rows,_=life(call,seed,frames,probes=probes,states=states)
        with worker(config) as run:
            report('trunk',rows,[dict(scores=forecasts(r,probes[i]),
                cuts=forks(run,states[i],r,probes[i])) for i,r in enumerate(rows)])
        report('flat',life(call,seed,frames,cut={'flat':True})[0])
        report('tide',life(call,seed,frames,tide=True)[0])
        if seed==461:
            report('pulseArena',life(call,seed,140,model=Arena)[0])


if __name__=='__main__':
    study(int(sys.argv[1]))
