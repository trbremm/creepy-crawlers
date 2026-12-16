"""Continuous ring, motion-dependent exposure and no scheduled onset of need."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from .grain import ROOT,save

GOAL = "Yes, do it"
CONTEXT = ("What is the smallest set of physical relationships from which an organism can develop "
           "its own reasons for doing things? Can Frankenbolt develop a reason to remember "
           "something that neither he nor we knew would matter?")
SEEDS = range(4101,4133)
STEPS = 160
RADIUS = 2.4
DAMP = .97


def terrain(seed):
    import numpy as np
    # Fixed local textures and independent forces at each outgoing edge.
    rng = np.random.default_rng(seed)
    textures = rng.uniform(-.12,.12,(8,2))
    angle = rng.uniform(-np.pi,np.pi,(8,2))
    pushes = .42*np.stack((np.cos(angle),np.sin(angle)),axis=-1)
    return textures,pushes


def strain(load):
    import numpy as np
    return load*max(0.,1.-RADIUS/max(1e-12,np.linalg.norm(load)))


def step(brain,world,site,load):
    import numpy as np
    textures,pushes = world
    intent = brain.approach(textures[site],strain(load))
    side = int(intent["request"][0]>0)
    direction = 2*side-1
    push = pushes[site,side]
    updated = DAMP*load+push
    brain.contact(direction,push,strain(updated))
    event = dict(site=site,load=load.tolist(),request=intent["request"][0],
                 motion=direction,push=push.tolist(),after=updated.tolist(),
                 prediction=intent["recall"][side][0])
    return (site+direction)%len(textures),updated,event


def worker(temp,resume):
    import numpy as np
    attempts = []
    def guard(event,args):
        if event.startswith(("socket.","subprocess.","os.system")):
            attempts.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    from volumes.incidental import Walker,ARMS
    board = json.loads((temp/"board.json").read_bytes())
    lives = []
    for seed in SEEDS:
        world = terrain(seed)
        for arm in ARMS:
            brain = Walker(board,seed+10000,arm)
            site,load = 0,np.zeros(2)
            events = []
            file = temp/f"{arm}-{seed}.npz"
            for t in range(STEPS//2 if resume else 0,STEPS):
                if t==STEPS//2:
                    if resume:
                        with np.load(file,allow_pickle=False) as cp:
                            site,load = int(cp["site"]),cp["load"]
                            brain.rng.bit_generator.state = json.loads(str(cp["rng"]))
                            brain.tissue.rest[:] = cp["rest"]
                            brain.tissue.active[:] = cp["active"]
                    else:
                        np.savez(file,site=site,load=load,rng=json.dumps(brain.rng.bit_generator.state),
                                 rest=brain.tissue.rest,active=brain.tissue.active)
                site,load,e = step(brain,world,site,load)
                events.append(e)
            lives.append(dict(seed=seed,arm=arm,events=events))
    if attempts or any(name.startswith(("pandora.hive","agent_shelf","openai")) for name in sys.modules):
        raise RuntimeError("Hive disconnection failed")
    (temp/("tail.json" if resume else "full.json")).write_text(json.dumps(lives,allow_nan=False))


def assess(lives):
    from math import hypot
    from statistics import mean
    def cost(e):
        return max(0.,hypot(*e["after"])-RADIUS)
    data = {(r["seed"],r["arm"]):r["events"] for r in lives}
    first = {}
    for seed in SEEDS:
        events = data[seed,"all"]
        first[seed] = next((i for i,e in enumerate(events) if hypot(*e["load"])>RADIUS),None)
    scores = {}
    for arm in sorted({r["arm"] for r in lives}):
        rows = [data[seed,arm] for seed in SEEDS]
        chosen = []
        for seed,i in first.items():
            if i is None:
                continue
            events = data[seed,arm]
            assert events[i]["load"]==data[seed,"all"][i]["load"]
            chosen.append(cost(events[i]))
        scores[arm] = dict(first_mean=mean(chosen) if chosen else None,
                           lifetime_mean=mean(cost(e) for row in rows for e in row))
    return dict(first_index={str(k):v for k,v in first.items()},scores=scores)


def run(folder,verify):
    from mendel import oriented
    parent = ROOT/"frankenbolt-grain/strip"
    card = json.loads((parent/"genome.json").read_bytes())
    board = oriented.grow(card)
    if board!=json.loads((parent/"board.json").read_bytes()):
        raise ValueError("Changed founder")
    request = dict(request=GOAL,context=CONTEXT,operation="pandora/incidental.py",
                   body="simulated ring",need="Measure use of once harmless contact",
                   missing=["learned bodily value","learned memory selection","physical transfer"])
    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        save(temp/"board.json",board)
        for part in ("full","tail"):
            subprocess.run([sys.executable,"-B","-m","pandora.incidental",name,part],cwd=ROOT,check=True)
        lives = json.loads((temp/"full.json").read_bytes())
        tails = json.loads((temp/"tail.json").read_bytes())
        for a,b in zip(lives,tails,strict=True):
            if dict(a,events=a["events"][STEPS//2:])!=b:
                raise RuntimeError("Restart diverged")
        scores = assess(lives)
        for key,value in (("request",request),("genome",card),("board",board),("results",scores)):
            path = folder/(key+".json")
            if verify:
                if json.loads(path.read_bytes())!=value:
                    raise ValueError(path)
            else:
                save(path,value)
        archive = folder/"lives.json.gz"
        if verify:
            if json.loads(gzip.decompress(archive.read_bytes()))!=lives:
                raise ValueError(archive)
        else:
            archive.write_bytes(gzip.compress(json.dumps(lives,allow_nan=False).encode(),mtime=0))
        return dict(replayed=verify,restarts=len(lives),arms=scores["scores"])


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False)


def verify(folder):
    return run(Path(folder),True)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail")
