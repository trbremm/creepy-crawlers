"""An offline explorer's experience. Only the first five measurements form a key."""
from random import Random
import sys
import numpy as np
from .horizon_transfer import HOME, OUT, read, save

TASKS = ("motion","memory")


def address(world,path):
    i,j = path["first_five"][-1]
    a,b,c = world[0,0][:2],world[i,0][:2],world[i,j][:2]
    return "".join(str(int(x)) for x in (a[0]<b[0],a[1]<b[1],c.mean()<b.mean()))


def learn(samples, width=3):
    trace = {}
    for key,delta in samples:
        cell = trace.setdefault(key[:width],dict(n=0,total=0.))
        cell["n"] += 1
        cell["total"] += float(delta)
    return trace


def recall(trace,key):
    return int(trace.get(key,{}).get("total",0.) < -1e-12)


def train(task):
    archive = read(HOME/"designers/exams.json")
    design = np.array(archive["physical" if task=="motion" else task])
    paths = read(OUT/"branch-choices.json")[task]
    old = np.array(read(OUT/("branch-"+task+".json")))[:,:,:,:2].mean(axis=(0,3))*30
    samples = []
    for world,fold in zip(design,paths,strict=True):
        for p in fold["paths"]:
            a,b = map(tuple,p["chosen"])
            samples.append((address(world,p),old[b]-old[a]))
    rng = Random(213)
    keys,values = zip(*samples)
    noise = [learn(zip(keys,rng.sample(values,len(values)))) for _ in range(100)]
    return dict(trace=learn(samples),two=learn(samples,2),overall=learn(samples,0),
                shuffled=noise)


if __name__ == "__main__":
    save("trace-frozen",{k:train(k) for k in TASKS},"--verify" in sys.argv)
