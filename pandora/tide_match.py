"""Give a temporary change and a durable change the same initial physical input."""
import random
import subprocess
from mendel import hemispheres
from .context_probe import pulses
from .cord_life import encode,ROOT


def ambiguous(body,seed,count=500,continuous=False):
    rng=random.Random(seed)
    levels=[]
    for _ in range(count):
        a,b=rng.uniform(.7,1.3),rng.uniform(.7,1.3)
        if continuous and levels:
            a=levels[-1]
        levels.extend([a]*rng.randint(5,12)+[b]+[rng.choice([a,b])]*rng.randint(3,8))
    return pulses(body,seed,len(levels),levels=levels)


def main(retrain=False,relative=False,control=False,continuous=False,reset=False):
    card=hemispheres.persistence() if relative and not control else hemispheres.tide()
    g=hemispheres.grow(card)['body']['ears']['returns']
    seeds=(811,829,857) if retrain else (641,673,709)
    if relative:
        seeds=(1103,1123,1151) if continuous else (911,941,971)
    for body in ('yin','yang'):
        for seed in seeds:
            rng=random.Random(seed)
            schedule=[]
            for _ in range(80):
                a,b=rng.sample([.79,.93,1.14,1.22],2)
                schedule.append([a]*8+[b]*5)
            tests={}
            for key in ('stay','revert'):
                levels=[v for row in schedule for v in (row if key=='stay' else row[:9]+row[:4])]
                tests[key]=[r[2] for r in pulses(body,seed+10000,len(levels),levels=levels)]
            if relative:
                rows=ambiguous(body,seed,220,continuous and not reset)
            elif retrain:
                rows=ambiguous(body,seed)
            else:
                rows=pulses(body,seed,200,'mixed')
            training=[r[2] for r in rows]
            report=subprocess.check_output(['node','pandora/tide_match.mjs'],cwd=ROOT,
                 input=encode(dict(g=g,body=body,seed=seed,training=training,tests=tests)))
            print(report.decode().strip(),flush=True)


if __name__=='__main__':
    import sys
    main('--retrain' in sys.argv,'--relative' in sys.argv,'--control' in sys.argv,'--continuous' in sys.argv,'--reset' in sys.argv)
