"""Give a temporary change and a durable change the same initial physical input."""
import random
import subprocess
from mendel import hemispheres
from .context_probe import pulses
from .cord_life import encode,ROOT


def ambiguous(body,seed):
    rng=random.Random(seed)
    levels=[]
    for _ in range(500):
        a,b=rng.uniform(.7,1.3),rng.uniform(.7,1.3)
        levels.extend([a]*rng.randint(5,12)+[b]+[rng.choice([a,b])]*rng.randint(3,8))
    return pulses(body,seed,len(levels),levels=levels)


def main(retrain=False):
    g=hemispheres.grow(hemispheres.tide())['body']['ears']['returns']
    for body in ('yin','yang'):
        for seed in ((811,829,857) if retrain else (641,673,709)):
            rng=random.Random(seed)
            schedule=[]
            for _ in range(80):
                a,b=rng.sample([.79,.93,1.14,1.22],2)
                schedule.append([a]*8+[b]*5)
            tests={}
            for key in ('stay','revert'):
                levels=[v for row in schedule for v in (row if key=='stay' else row[:9]+row[:4])]
                tests[key]=[r[2] for r in pulses(body,seed+10000,len(levels),levels=levels)]
            training=[r[2] for r in (ambiguous(body,seed) if retrain else pulses(body,seed,200,'mixed'))]
            report=subprocess.check_output(['node','pandora/tide_match.mjs'],cwd=ROOT,
                 input=encode(dict(g=g,body=body,seed=seed,training=training,tests=tests)))
            print(report.decode().strip(),flush=True)


if __name__=='__main__':
    import sys
    main('--retrain' in sys.argv)
