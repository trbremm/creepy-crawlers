"""An old background pressure returns at the same two booths after 144 visits."""
import copy
import json
from pathlib import Path
import sys
from .reinforcers import TOUCH, SPAN, record, attempt, run, schedule
from .glands import dock_rows, recover

GOAL = "Let's try it. Run the five configurations and see if Frankenbolt can rediscover the relevance of an old experience when similar circumstances recur."
STUDY = (GOAL,"Pressure recurrence, three-visit inspection feedback delay","recurrence",
         "Compare regulated, spatial, temporal, combined and scrambled phase windows")


def background(target,second=False):
    return (.06*(-1 if target else 1)*(-1 if second else 1),0.)


def probes(reader,c,old):
    """Frozen forks. No intervention can affect a later training visit."""
    import numpy as np
    g = reader.gate
    base = reader.memory
    state = g.rng.bit_generator.state
    needs = np.array([.9,.2] if c["target"]==0 else [.2,.9])
    x = background(c["target"])[0]
    cases = {"exact":(x,0.),"near":(.9*x,.004),"recent":(-x,0.),
             "strange":(0.,.06),"erased":(.9*x,.004),"only_old":(.9*x,.004)}
    result = {}
    for name,pads in cases.items():
        reader.memory = base-old if name=="erased" else old if name=="only_old" else base
        reader.sense(pads)
        columns = []
        for touch in TOUCH[:2]:
            g.rng.bit_generator.state = state
            columns.append([reader.ask(touch,needs)[1] for _ in range(32)])
        result[name] = columns
    reader.memory = base
    g.rng.bit_generator.state = state
    return result


def worker(temp,resume):
    import numpy as np
    import torch
    attempts = []
    def guard(event,args):
        if event.startswith(("socket.","subprocess.","os.system")):
            attempts.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    from volumes.endurance import Texture
    from volumes.recurrence import Recurrence, ARMS, DELAY
    board = json.loads((temp/"board.json").read_bytes())
    rows,readers,plans,lives = [],[],[],[]
    for parent in dock_rows(board,temp,resume):
        plan = list(schedule(parent[2]["seed"]))
        for arm in ARMS:
            b,g,c = copy.deepcopy(parent)
            rows.append((b,g,c))
            plans.append(plan)
            readers.append(Recurrence(g,arm))
            lives.append(dict(course=dict(c,arm=arm),training=[]))
    texture = Texture([c["seed"] for _,_,c in rows])
    transit = np.zeros((len(rows),DELAY,2,2))
    snapshots = {}
    for i in range(SPAN if resume else 0,2*SPAN):
        if i==SPAN:
            for n,((b,g,c),reader) in enumerate(zip(rows,readers)):
                record(temp/f"gate{n}.npz",b,g,reader,resume)
            if resume:
                transit[:] = np.load(temp/"transit.npy",allow_pickle=False)
            else:
                np.save(temp/"transit.npy",transit)
        loss = texture.approach([True]*len(rows))
        for (_,_,c),reader in zip(rows,readers):
            reader.sense(background(c["target"],i>=SPAN))
        events = [attempt(row,r,p[i],v) for row,r,p,v in zip(rows,readers,plans,loss,strict=True)]
        after = texture.finish([int(not e["delivered"]) for e in events])
        for n,((_,g,c),reader,life,e,a) in enumerate(zip(rows,readers,lives,events,after,strict=True)):
            start,before,mid,end = (np.array(e[k]) for k in ("start","before","immediate","final"))
            rested = recover(before,mid,end,e["bored"]-a,False,False)
            g.settle(before,mid,end,float(a),rested)
            slot = transit[n,i%DELAY]
            trace = reader.advance(slot if i>=DELAY else None)
            slot[:] = start,rested
            e.update(rested=rested.tolist(),fields=trace,after=float(a),pads=reader.pads)
            life["training"].append(e)
            if i==SPAN+DELAY-1:
                # The last first-world write has just arrived. This shadow
                # is never supplied to a reader during life.
                snapshots[n] = reader.memory.copy()
    for n,((_,g,c),reader,life) in enumerate(zip(rows,readers,lives)):
        life["return"] = probes(reader,c,snapshots[n]*.999**(SPAN-DELAY))
    if attempts or any(name.startswith(("pandora.hive","agent_shelf","openai")) for name in sys.modules):
        raise RuntimeError("Disconnection failed")
    (temp/("tail.json" if resume else "full.json")).write_text(json.dumps(lives,allow_nan=False))


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False,study=STUDY)


def verify(folder):
    return run(Path(folder),True,study=STUDY)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail")
