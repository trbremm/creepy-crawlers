"""Rare contacts on a moving strip under continuous tension."""
from pathlib import Path
import json
import sys
from .sleep import SEEDS,FORKS,BLOCK,PAUSE,run,strain

GOAL = "Let's try it. Give Frankenbolt rare but consequential experiences alongside frequent but insignificant ones. Can he learn what to remember based on the consequences of forgetting? Then run the five-way sleep experiment again."
MODES = ("predict","size","reverse","adaptive")


def world(seed):
    import numpy as np
    # A textured strip moves past the body. Turning determines the actual push.
    rng = np.random.default_rng(seed+8400)
    zones,order = [],[]
    sign = 1 if seed%2 else -1
    for z in range(3):
        places = []
        for j in range(8):
            group = j%2 if j>=2 else 2
            y = (sign,-sign,0)[group]*.095+rng.uniform(-.011,.011)
            x = -.16+z*.16+rng.uniform(-.011,.011)+(j-3.5)*.017
            # 0 and 1 common, 2 through 5 repeated calibration contacts,
            # 6 and 7 one-off contacts with the same force magnitude.
            if group==2:
                p = [.025,-.025]
            elif group==0:
                p = [.55,-.55]
            else:
                value = (.55 if j==3 else -.55) if j!=7 else float(rng.choice([-.55,.55]))
                p = [value,value]
            places.append((np.array([x,y]),rng.permutation(p)))
        zones.append(places)
        if z<2:
            block = [(z,int(j)) for j in rng.permutation([0,1]*23+[2,3,4,5]*8)]
            for j in rng.permutation([6,7]):
                block.insert(68,(z,int(j)))
            order.extend(block)
    order.extend([(1,int(j)) for j in rng.permutation([0,1]*12+[2,3,4,5]*2)])
    order.extend([(z,j) for z in range(2) for j in (6,7,0,1)]*4)
    return zones,order


def life(board,seed,mode):
    from volumes.rare import Learner
    return Learner(board,seed+10000,mode)


def checkpoint(file,b,body=None):
    import numpy as np
    t = b.tissue
    if body is not None:
        np.savez_compressed(file,load=body[0],heat=body[1],rng=json.dumps(b.rng.bit_generator.state),
                            mask=json.dumps(b.mask_rng.bit_generator.state),exposure=b.exposure,
                            rest=t.rest,address=t.address,credit=t.credit,scale=t.scale,cursor=t.cursor)
    else:
        with np.load(file,allow_pickle=False) as cp:
            for k in ("rest","address","credit","scale"):
                setattr(t,k,cp[k])
            t.cursor = int(cp["cursor"])
            b.rng.bit_generator.state = json.loads(str(cp["rng"]))
            b.mask_rng.bit_generator.state = json.loads(str(cp["mask"]))
            b.exposure = cp["exposure"]
            return cp["load"],float(cp["heat"])


def tick(b,env,body,i,quiet=None):
    import numpy as np
    load,heat = body
    t = b.tissue
    cost = t.expense()+.15
    t.maintain(heat,"adaptive")
    heat = .9*heat+.01*cost
    e = dict(upkeep=cost,heat=heat)
    load = .25*load+np.array([2.25,0.])
    if quiet:
        b.quiet(quiet in ("prune","both") and i==160,quiet in ("replay","both"))
        b.rng.normal(0,.35,(2,len(t.axis)))
    else:
        z,j = env[1][i]
        tex,p = env[0][z][j]
        intent = b.approach(tex,strain(load,heat),probe=i>=160)
        side = int(intent["request"][0]>0)
        push = np.array([p[side],0.])
        load += push
        b.contact(2*side-1,push)
        e.update(zone=z,j=j,request=intent["request"][0],side=side,push=float(push[0]),
                 known=b.known,blocked=b.blocked,saving=b.saving)
    e.update(strain=float(np.linalg.norm(strain(load,heat))),contacts=len(t.address))
    return (load,heat),e


def probe(b,env):
    # Frozen forks. Same imposed strain and fluctuations for every contact.
    import numpy as np
    t = b.tissue
    records = []
    state = b.rng.bit_generator.state
    for z,places in enumerate(env[0]):
        for j,(tex,p) in enumerate(places):
            b.rng.bit_generator.state = state
            out = b.approach(tex,np.array([1.,0.]),probe=True)
            side = int(out["request"][0]>0)
            matches = [t.key(b.stationary,m) for m in b.motors]
            active = [int(w.argmax()) for w in matches if len(w) and w.max()>t.cfg["match"]]
            records.append(dict(zone=z,j=j,n=len(active),credit=[float(t.credit[k].mean()) for k in active],
                                side=side,excess=float(p[side]-min(p)),
                                error=float(np.mean((np.array(out["recall"])[:,0,0]+p)**2))))
    b.rng.bit_generator.state = state
    return dict(records=records,contacts=len(t.address),expense=t.expense()+.15,
                calibration=float(np.linalg.norm(t.scale-1)))


def worker(folder,stage):
    import numpy as np
    attempts = []
    def guard(event,args):
        if event.startswith(("socket.","subprocess.","os.system")):
            attempts.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    board = json.loads((folder/"board.json").read_bytes())
    rows = []
    for seed in SEEDS:
        env = world(seed)
        if stage in ("train","resume"):
            for mode in MODES:
                b = life(board,seed,mode)
                file = folder/f"{seed}-{mode}.npz"
                resume = stage=="resume"
                body = checkpoint(file,b) if resume else (np.array([3.,0.]),0.)
                events = []
                for i in range(BLOCK if resume else 0,2*BLOCK):
                    if i==BLOCK and not resume:
                        checkpoint(file,b,body)
                    body,e = tick(b,env,body,i)
                    events.append(e)
                if mode=="adaptive" and not resume:
                    checkpoint(folder/f"adult-{seed}.npz",b,body)
                rows.append(dict(seed=seed,mode=mode,events=events,probe=probe(b,env)))
        else:
            for arm in FORKS:
                b = life(board,seed,"adaptive")
                body = checkpoint(folder/f"adult-{seed}.npz",b)
                before = probe(b,env)
                interval,after = [],[]
                for i in range(2*BLOCK,2*BLOCK+PAUSE):
                    body,e = tick(b,env,body,i,None if arm=="wake" else arm)
                    interval.append(e)
                test = probe(b,env)
                for i in range(2*BLOCK+PAUSE,2*BLOCK+2*PAUSE):
                    body,e = tick(b,env,body,i)
                    after.append(e)
                rows.append(dict(seed=seed,arm=arm,before=before,interval=interval,probe=test,after=after))
    if attempts or any(name.startswith(("pandora.hive","agent_shelf","openai")) for name in sys.modules):
        raise RuntimeError("Hive disconnection failed")
    (folder/(stage+".json")).write_text(json.dumps(rows,allow_nan=False))


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False,rare_goal=GOAL)


def verify(folder):
    return run(Path(folder),True,rare_goal=GOAL)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2])
