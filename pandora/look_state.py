"""Offline inspection of predecision state in a replayed #350 school."""
import json
import sys
from .seebug_look import fork, genome, run, panel, digest
from .look_exam import transfer


def inspect(seed, sham):
    body,_=fork()
    board=genome.grow(genome.write(body['gene'],seed,.1,True))
    lessons=panel(seed,3100,sham,True)
    state=run(body,board,[dict(cases=lessons,teach=True)])[0]['state']
    cases=transfer(seed,sham)
    trial=run(body,board,[dict(saved=state,cases=cases)])[0]
    choices=[]
    for i,r in enumerate(trial['rows']):
        start=r['start']
        loads=start['loads']
        margin=loads[0]-max(loads[4:7])
        assert r['look']==(margin>=0)
        choices.append(dict(index=i,field=start['field'],loads=loads,margin=margin,action=start['action']))
    return dict(seed=seed,sham=sham,checkpoint=digest(state),rng=state['rng'],choices=choices)


if __name__=='__main__':
    print(json.dumps(inspect(int(sys.argv[1]),bool(int(sys.argv[2]))),allow_nan=False))
