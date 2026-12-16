"""Two changing inspection booths and one repetitive paying route."""
import copy
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from .grain import ROOT, checkpoint, save
from .glands import dock_rows, recover
from .endurance import visit

GOAL = "Run that"
CONTEXT = ("Existing glands, fixed reinforcement, self-tuning reinforcement and interacting "
           "glands with self-tuning reinforcement. Delayed and deceptive rewards, painful "
           "discovery and repetitive productive tasks. Then change the rules. "
           "Does he seek information because it helps satisfy future needs?")
SPAN = 144
TOUCH = ((.12,0.),(0.,.12),(-.12,0.))


def schedule(seed):
    import numpy as np
    rng = np.random.default_rng(seed+505)
    for half in range(2):
        for _ in range(SPAN//12):
            # Each variable booth has the same four supply x sham combinations.
            for code in rng.permutation(12):
                booth,k = divmod(int(code),4)
                full = booth==2 or bool(k%2)
                useful = booth==(half+seed%2)%2
                signal = int(not full) if useful or booth==2 else k//2
                yield booth,full,signal,("steady" if booth==2 else "useful" if useful else "sham")


def record(path,b,g,reader,resume):
    import numpy as np
    arrays = dict(rest=g.tissue.rest,interest=g.interest.rest,release=g.release,base=g.fluid)
    arrays.update({k:getattr(reader,k) for k in reader.state})
    if resume:
        with np.load(path,allow_pickle=False) as cp:
            for name,array in arrays.items():
                array[:] = cp[name]
            b.rng.bit_generator.state = json.loads(str(cp["bs"]))
            g.rng.bit_generator.state = json.loads(str(cp["gs"]))
    else:
        np.savez(path,**arrays,bs=json.dumps(b.rng.bit_generator.state),
                 gs=json.dumps(g.rng.bit_generator.state))


def attempt(row,reader,case,loss):
    import numpy as np
    b,g,c = row
    booth,full,signal,kind = case
    needs = np.array([.9,.2])
    start = needs[::-1].copy() if c["target"] else needs.copy()
    inspect,request = reader.ask(TOUCH[booth],start)
    loads = needs+.025*inspect
    cue = signal if inspect else 0
    e = visit(row,cue,loads,float(loss),1.,"long",stocked=full)
    e.update(booth=booth,kind=kind,full=full,signal=signal,inspect=inspect,
             request=request,start=start.tolist())
    return e


def worker(temp,resume,*,stress=False):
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
    if stress=='regulation':
        from volumes.regulation import Regulate as Inspect, ARMS
    elif stress:
        from volumes.stress_flow import Stress as Inspect, ARMS
    else:
        from volumes.reinforcers import Inspect, ARMS
    board = json.loads((temp/"board.json").read_bytes())
    rows,readers,plans,lives = [],[],[],[]
    for parent in dock_rows(board,temp,resume):
        plan = list(schedule(parent[2]["seed"]))
        for arm in ARMS:
            b,g,c = copy.deepcopy(parent)
            rows.append((b,g,c))
            plans.append(plan)
            readers.append(Inspect(g,arm))
            lives.append(dict(course=dict(c,arm=arm),training=[]))
    texture = Texture([c["seed"] for _,_,c in rows])
    for i in range(SPAN if resume else 0,2*SPAN):
        if i==SPAN:
            for n,((b,g,c),reader) in enumerate(zip(rows,readers)):
                record(temp/f"gate{n}.npz",b,g,reader,resume)
        loss = texture.approach([True]*len(rows))
        events = [attempt(row,r,p[i],v) for row,r,p,v in zip(rows,readers,plans,loss,strict=True)]
        after = texture.finish([int(not e["delivered"]) for e in events])
        for (_,g,_),reader,life,e,a in zip(rows,readers,lives,events,after,strict=True):
            start,before,mid,end = (np.array(e[k]) for k in ("start","before","immediate","final"))
            rested = recover(before,mid,end,e["bored"]-a,False,False)
            g.settle(before,mid,end,float(a),rested)
            trace = reader.learn(start,end,rested)
            e.update(rested=rested.tolist(),fields=trace,after=float(a))
            life["training"].append(e)
    if attempts or any(name.startswith(("pandora.hive","agent_shelf","openai")) for name in sys.modules):
        raise RuntimeError("Disconnection failed")
    (temp/("tail.json" if resume else "full.json")).write_text(json.dumps(lives,allow_nan=False))


def assess(lives):
    out = {}
    for arm in sorted({r["course"]["arm"] for r in lives}):
        rows = [r["training"] for r in lives if r["course"]["arm"]==arm]
        out[arm] = {}
        for start in range(0,2*SPAN,SPAN//2):
            events = [e for row in rows for e in row[start:start+SPAN//2]]
            block = out[arm][str(start)] = {}
            for kind in ("useful","sham","steady"):
                cases = [e for e in events if e["kind"]==kind]
                block[kind] = dict(n=len(cases),inspect=sum(e["inspect"] for e in cases),
                    correct=sum(bool(e["delivered"])==e["full"] for e in cases),
                    cost=round(sum(sum(x*x for x in e["rested"]) for e in cases)/len(cases),6))
    return out


def run(folder,verify,*,study=None):
    from mendel import oriented
    parent=ROOT/"frankenbolt-grain/strip"
    card=json.loads((parent/"genome.json").read_bytes())
    board=oriented.grow(card)
    if board!=json.loads((parent/"board.json").read_bytes()):
        raise ValueError("Changed founder")
    if study is None:
        study = (GOAL,CONTEXT,"reinforcers","Test the bodily value of paying to inspect")
    goal,context,module,need = study
    request=dict(request=goal,context=context,operation=f"pandora/{module}.py",body="simulated T1 strip",
                 need=need,
                 missing=["learned horizon timing","subjective boredom","physical transfer"])
    with tempfile.TemporaryDirectory() as name:
        temp=Path(name)
        save(temp/"board.json",board)
        for part in ("full","tail"):
            subprocess.run([sys.executable,"-B","-m","pandora."+module,name,part],cwd=ROOT,check=True)
        lives=json.loads((temp/"full.json").read_bytes())
        tails=json.loads((temp/"tail.json").read_bytes())
        for a,b in zip(lives,tails,strict=True):
            if dict(a,training=a["training"][SPAN:])!=b:
                raise RuntimeError("Restart diverged")
        scores=assess(lives)
        for key,value in (("request",request),("genome",card),("board",board),("results",scores)):
            path=folder/(key+".json")
            if verify:
                if json.loads(path.read_bytes())!=value:
                    raise ValueError(path)
            else:
                save(path,value)
        archive=folder/"lives.json.gz"
        if verify:
            if json.loads(gzip.decompress(archive.read_bytes()))!=lives:
                raise ValueError(archive)
        else:
            archive.write_bytes(gzip.compress(json.dumps(lives,allow_nan=False).encode(),mtime=0))
        return dict(replayed=verify,restarts=len(lives),arms=len(scores))


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False)


def verify(folder):
    return run(Path(folder),True)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail")
