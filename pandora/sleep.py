"""Heat from storage, then five equal-duration forks of a continuous ring life."""
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from .grain import ROOT,save
from .incidental import terrain,SEEDS,DAMP,RADIUS

GOAL = "Let's try it. Give remembering a physical cost and see if Frankenbolt can learn what to remember and what to forget. Then run the five-way sleep experiment."
MODES = ("free","keep","uniform","adaptive")
FORKS = ("wake","rest","replay","prune","both")
BLOCK = 80
PAUSE = 32


def world(seed):
    import numpy as np
    # Change surroundings, never reset the body. Neither the season nor the
    # repeatability of a force is passed to the volume.
    rng = np.random.default_rng(seed+30000)
    zones = [terrain(seed+1000*i) for i in range(3)]
    stable = rng.integers(2,size=(3,8))
    a = rng.uniform(-np.pi,np.pi,2*BLOCK+2*PAUSE)
    weather = .42*np.stack((np.cos(a),np.sin(a)),axis=1)
    return zones,stable,weather


def strain(load,heat):
    import numpy as np
    return load*max(0.,1.-RADIUS/(1+heat)/max(1e-12,np.linalg.norm(load)))


def tick(brain,env,body,t,quiet=None):
    import numpy as np
    site,load,heat = body
    zone = int(t>=BLOCK)
    zones,stable,weather = env
    textures,pushes = zones[zone]
    cost = brain.tissue.expense()
    brain.tissue.maintain(heat,brain.mode)
    heat = .9*heat+(.0 if brain.mode=="free" else .01*cost)
    event = dict(site=site,heat=heat,upkeep=cost)
    if quiet:
        brain.quiet(quiet in ("prune","both") and t==2*BLOCK,quiet in ("replay","both"))
        # Match the motor noise clock without generating any sensory feedback.
        brain.rng.normal(0,.35,(2,len(brain.tissue.axis)))
        load = DAMP*load
    else:
        intent = brain.approach(textures[site],strain(load,heat))
        side = int(intent["request"][0]>0)
        direction = 2*side-1
        fixed = bool(stable[zone,site]==side)
        push = pushes[site,side] if fixed else weather[t]
        load = DAMP*load+push
        brain.contact(direction,push)
        event.update(side=side,fixed=fixed,request=intent["request"][0],push=push.tolist())
        site = (site+direction)%8
    event.update(load=load.tolist(),strain=float(np.linalg.norm(strain(load,heat))),
                 contacts=len(brain.tissue.address))
    return (site,load,heat),event


def checkpoint(file,brain,body=None):
    import numpy as np
    tissue = brain.tissue
    if body is not None:
        site,load,heat = body
        np.savez_compressed(file,site=site,load=load,heat=heat,
                            rng=json.dumps(brain.rng.bit_generator.state),cursor=tissue.cursor,
                            address=tissue.address,rest=tissue.rest,credit=tissue.credit,scale=tissue.scale)
    else:
        with np.load(file,allow_pickle=False) as cp:
            brain.rng.bit_generator.state = json.loads(str(cp["rng"]))
            tissue.cursor = int(cp["cursor"])
            for name in ("address","rest","credit","scale"):
                setattr(tissue,name,cp[name])
            return int(cp["site"]),cp["load"],float(cp["heat"])


def probe(brain,env):
    # Read the same receptor projections the motor sheets receive, with no writes.
    import numpy as np
    from volumes.oriented import Tissue
    t = brain.tissue
    zones,stable,_ = env
    records = []
    for z,(textures,pushes) in enumerate(zones):
        for j,tex in enumerate(textures):
            history = np.zeros_like(brain.stationary)
            history[0] = tex
            for side,motor in enumerate(brain.motors):
                raw = Tissue.key(t,history,motor)
                weights = t.match(raw)
                present = bool(len(weights) and weights.max()>t.cfg["match"])
                field = np.einsum("i,ij->j",weights,t.rest[0])*t.scale
                prediction = -field @ t.axis*(2/len(field))
                fixed = bool(stable[z,j]==side)
                target = pushes[j,side] if fixed else np.zeros(2)
                records.append(dict(zone=z,site=j,side=side,fixed=fixed,present=present,
                                    credit=float(t.credit[weights.argmax()].mean()) if present else 0.,
                                    amplitude=float(np.linalg.norm(prediction)),
                                    error=float(np.sum((prediction-target)**2))))
    return dict(records=records,contacts=len(t.address),expense=t.expense(),
                calibration=float(np.linalg.norm(t.scale-1)))


def life(board,seed,mode):
    from volumes.sleep import Sleeper
    return Sleeper(board,seed+10000,mode)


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
                body = checkpoint(file,b) if resume else (0,np.zeros(2),0.)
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


def run(path,verify,*,rare_goal=None):
    from mendel import sleep
    parent = ROOT/"frankenbolt-grain/strip"
    genome = sleep.write(json.loads((parent/"genome.json").read_bytes()))
    module = "sleep" if rare_goal is None else "rare"
    if rare_goal is not None:
        from mendel import rare
        genome = rare.write(genome)
        board = rare.grow(genome)
    else:
        board = sleep.grow(genome)
    request = dict(request=GOAL,operation="pandora/sleep.py",body="simulated ring",
                   need="Pay for memory, then compare five same-age forks before feedback",
                   missing=["autonomous sleep onset","physical transfer","learned replay timing"])
    if rare_goal is not None:
        request.update(request=rare_goal,operation="pandora/rare.py",body="simulated moving strip",
                       need="Learn omission costs and probe held-out rare encounters across five forks")
    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        save(temp/"board.json",board)
        def execute(stage):
            subprocess.run([sys.executable,"-B","-m","pandora."+module,name,stage],cwd=ROOT,check=True)
            return json.loads((temp/(stage+".json")).read_bytes())
        train = execute("train")
        tail = execute("resume")
        for a,b in zip(train,tail,strict=True):
            if dict(a,events=a["events"][BLOCK:])!=b:
                raise RuntimeError("Training restart diverged")
        forks = execute("forks")
        adult = {r["seed"]:r["probe"] for r in train if r["mode"]=="adaptive"}
        if any(r["before"]!=adult[r["seed"]] for r in forks):
            raise RuntimeError("Fork did not resume adult")
        for key,value in (("request",request),("genome",genome),("board",board)):
            file = path/(key+".json")
            if verify:
                if json.loads(file.read_bytes())!=value:
                    raise ValueError(file)
            else:
                save(file,value)
        for key,value in (("training",train),("forks",forks)):
            file = path/(key+".json.gz")
            if verify:
                if json.loads(gzip.decompress(file.read_bytes()))!=value:
                    raise ValueError(file)
            else:
                file.write_bytes(gzip.compress(json.dumps(value,allow_nan=False).encode(),mtime=0))
        for seed in SEEDS:
            file = f"adult-{seed}.npz"
            if verify:
                import numpy as np
                with np.load(path/file) as a,np.load(temp/file) as b:
                    if a.files!=b.files or any(not np.array_equal(a[k],b[k]) for k in a.files):
                        raise ValueError(file)
            else:
                shutil.copyfile(temp/file,path/file)
    return dict(replayed=verify,train_restarts=len(tail),adult_forks=len(forks))


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False)


def verify(folder):
    return run(Path(folder),True)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2])
