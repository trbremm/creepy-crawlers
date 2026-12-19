"""Open-loop roll assay. Collect peak speed, path and reach for separate readers."""
import json,random,math,subprocess
from mendel import hemispheres
from .compass import Arena
from .cord_life import encode,ROOT


def pulses(body,seed,blocks=50,challenge=None,*,levels=None):
    rng=random.Random(seed)
    a=Arena(body,seed+100,extent=(20.,20.))
    base=a.kernel[:]
    schedule=levels
    levels=[.7,1.,1.3]
    records=[]
    for j in range(blocks):
        v=levels[j%3] if j%6<3 else levels[2-j%3]
        count=rng.randint(10,25)
        if challenge:
            v=rng.choice([.79,.93,1.14,1.22] if challenge=='new' else levels)
            if challenge=="mixed" and j%2:
                v=rng.uniform(.7,1.3)
            count=rng.randint(8,28)
            slip=rng.randrange(2,count-2)
        if schedule is not None:
            count=1
            v=schedule[j]
        for k in range(count):
            shock=k==(slip if challenge else 6) and rng.random()<.45
            factor=rng.choice([.65,1.35]) if shock else v
            a.kernel=[u*factor for u in base]
            heading=rng.uniform(-math.pi,math.pi)
            t=peak=path=effort=reach=0.
            origin=a.p[:]
            while t<1.3:
                dt=rng.uniform(.09,.13 if body=='yin' else .11)
                sample=a.advance(dict(speed=1.275 if t<.19 else 0.,heading=heading),dt)
                if t<.60:
                    speed=math.hypot(*sample['velocity'])
                    peak=max(peak,speed)
                    path+=speed*dt
                    effort+=dt*(t<.19)
                    reach=max(reach,math.dist(origin,sample['position']))
                t+=dt
            records.append([peak,path/effort,reach/effort]+([shock,v] if challenge else []))
    return records


if __name__=='__main__':
    g=hemispheres.grow(hemispheres.context())['body']['ears']['context']
    subprocess.run(['node','pandora/context_probe.mjs'],cwd=ROOT,input=encode(dict(g=g,
        series={b:[pulses(b,s) for s in (11,23,37)] for b in ('yin','yang')})),check=True)
