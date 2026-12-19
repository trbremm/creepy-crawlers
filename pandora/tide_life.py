"""Paired simulated lifetimes. No physical commands or replayed choices."""
import copy
import math
from mendel import hemispheres
from .cord_life import founder,worker,day,encode,NAMES


def run(seed):
    config=founder(True)
    config['board']=hemispheres.grow(hemispheres.tide())

    def surface(t):
        return (.78,1.22,.96,1.18)[int(t//6)%4]

    def wake(w):
        angles=[[],[]]
        readings=[[],[]]

        def watch(i,c):
            if c['speed']:
                angles[i].append(c['heading'])
            if c['outcomes'][0] and 'context' in c['outcomes'][0]:
                readings[i].append(c['outcomes'][0]['context'])

        stats=day(w,seed+3000,240,watch,surface=surface)
        return stats,angles,readings

    with worker(config) as w:
        day(w,seed,360,surface=surface)
        before=w(save=True)
        w(night='dream')
        dawn=w(save=True)
        intact=wake(w)
    cut=copy.deepcopy(dawn)
    for i,b in enumerate(cut):
        for j,h in enumerate(b['brains']):
            s=h['ears']['transfer']
            assert s['sites']==before[i]['brains'][j]['ears']['transfer']['sites']
            assert not s['pending'] and not s['recent'] and s['lessons']
            s['sites']={}
    with worker(config,dawn) as w:
        assert wake(w)==intact
    with worker(config,cut) as w:
        control=wake(w)
    for i,name in enumerate(NAMES):
        a,b=intact[1][i],control[1][i]
        delta=[abs(math.degrees(math.remainder(x-y,math.tau))) for x,y in zip(a,b)]
        readings=intact[2][i]
        print(encode(dict(body=name,seed=seed,lessons=dawn[i]['brains'][0]['ears']['transfer']['lessons'],
            restart=True,moving=[len(a),len(b)],maxAngle=max(delta,default=0),
            updates=sum(abs(o['rate']-o['base'])>1e-8 for o in readings),
            tiles=[r[0][i]['tiles'] for r in (intact,control)],
            travel=[r[0][i]['travel'] for r in (intact,control)])).decode(),flush=True)


if __name__=='__main__':
    for seed in (331,419,557):
        run(seed)
