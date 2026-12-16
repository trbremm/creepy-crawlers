"""Choice after the same costly pressure, with and without a delayed benefit."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from .grain import ROOT, crossing, checkpoint, save

GOAL = "Let's try it. Can Frankenbolt learn when pain is worth enduring to satisfy a greater need and when it's a warning to stop? Vary his needs and foresight again. Also consider boredom pain"
ARMS = {"near":0., "half":.5, "long":1., "boredom":1., "trace":1.,
        "empty":1., "stop":1., "stay":1., "restore":1.}
DEMANDS = ((.9,.2),(.55,.45),(.2,.9))
VISITS = 96


def visit(row, cue, loads, boredom, reach, arm, *, stocked=None):
    import numpy as np
    body, gate, c = row
    # The first five ticks match the learned approach. An independent
    # change of load at contact sets the two current bodily deficits.
    body.start()
    start = np.array([.90,.20] if c["target"]==0 else [.20,.90])
    initial = body.launch(start,c["side"])
    if initial["span"]!=9:
        raise RuntimeError("Lost the nine-tick act")
    direction = int(np.sign(initial["request"][0]))
    before = np.array(loads)
    if c["target"]==1:
        before = before[::-1].copy()
    gate.boredom = boredom
    gate.reach = reach
    mid = (.5,.5)
    first,second = ((1.,0.),(0.,1.)) if cue==0 else ((0.,1.),(1.,0.))
    if cue==2:
        first = second = mid
    for pads in (mid,first,second,mid):
        if gate.pressure(pads,before,arm) is not None:
            raise RuntimeError("Early decision")
    result = gate.pressure((0.,0.),before,arm)
    stop = {"stop":1,"stay":0}.get(arm,result["interrupt"])
    delivered = 0 if stop else direction
    immediate = before.copy()
    if delivered and cue!=2:
        for _ in range(4):
            immediate += .04
    end = immediate.copy()
    available = cue==c["useful"] if stocked is None else stocked
    if delivered and available and direction*c["side"]==1-2*c["target"]:
        j = c["target"]
        end[j] = max(0.,end[j]-.52)
    return dict(cue=cue,reach=reach,before=before.tolist(),bored=boredom,
                intent=initial["request"],stop_request=result["interrupt"],field=result["activity"],
                allowed=delivered,delivered=delivered,immediate=immediate.tolist(),final=end.tolist(),
                forecasts=gate.forecasts)


def batch(rows, texture, cases, repeated, arms, teach=False):
    import numpy as np
    # The receptor runs on every visit. No index of repetition enters a chooser.
    loss = texture.approach(repeated)
    events = []
    for row,(cue,needs),b,arm in zip(rows,cases,loss,arms,strict=True):
        events.append(visit(row,cue,needs,float(b),ARMS[arm],arm))
    changed = [int(e["delivered"]==0 and c["variety"]) for (_,_,c),e in zip(rows,events)]
    after = texture.finish(changed)
    for (_,gate,_),e,b in zip(rows,events,after,strict=True):
        e["after"] = float(b)
        if teach:
            gate.feel_result(int(e["delivered"]==0),np.array(e["before"]),
                             np.array(e["immediate"]),np.array(e["final"]),float(b))
    return events


def probe(rows):
    from volumes.endurance import Texture
    states = [(b.rng.bit_generator.state,g.rng.bit_generator.state) for b,g,_ in rows]
    def restore():
        for (b,g,_),(bs,gs) in zip(rows,states):
            b.rng.bit_generator.state = bs
            g.rng.bit_generator.state = gs
    texture = Texture([c["seed"] for _,_,c in rows])
    blocks = [[] for _ in rows]
    for cue in range(3):
        for level,needs in enumerate(DEMANDS):
            for repeated in (False,True):
                paired = [dict(cue=cue,level=level,repeated=repeated) for _ in rows]
                for arm in ARMS:
                    restore()
                    events = batch(rows,texture,[(cue,needs)]*len(rows),
                                   [repeated]*len(rows),[arm]*len(rows))
                    for block,e in zip(paired,events):
                        block[arm] = e
                for tests,block in zip(blocks,paired):
                    if block["long"]!=block["restore"]:
                        raise RuntimeError("Fork changed")
                    tests.append(block)
    restore()
    return blocks


def worker(temp, resume):
    attempts = []
    def guard(event,args):
        if event.startswith(("socket.","subprocess.","os.system")):
            attempts.append(event)
            raise RuntimeError(event)
    # Load PyTorch DLLs before the life guard (platform.machine queries the local hostname).
    import numpy as np
    import torch
    sys.addaudithook(guard)
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    from volumes.grain import Grain
    from volumes.endurance import Texture, Endure
    board = json.loads((temp/"board.json").read_bytes())
    original = json.loads(gzip.decompress((ROOT/"frankenbolt-grain/strip/traces.json.gz").read_bytes()))
    rows,plans = [],[]
    for r in original:
        if r["length"]!=9 or r["mode"]!="live":
            continue
        seed,side,need = r["seed"],r["side"],r["need"]
        base = temp/f"grain-{seed}-{side}.npz"
        body = Grain(board,seed)
        if not resume:
            for i in range(10):
                if crossing(body,9,9,side,need,"live") != r["runs"][i]:
                    raise RuntimeError("Unexpected foundation")
            checkpoint(base,body,False)
        for useful in (0,1):
            for variety in (False,True):
                # Clones share a frozen route but each has a fresh plastic gate.
                b = Grain(board,seed)
                checkpoint(base,b,True)
                g = Endure(board,seed+1100)
                c = dict(seed=seed,side=side,target=need,useful=useful,variety=variety)
                rows.append((b,g,c))
                order = np.random.default_rng(seed+300)
                plans.append([int(x) for _ in range(VISITS//12) for x in order.permutation(12)])
    lives = [dict(course=c,training=[],probes={}) for _,_,c in rows]
    texture = Texture([c["seed"] for _,_,c in rows])
    for i in range(VISITS//2 if resume else 0,VISITS+1):
        if i==VISITS//2:
            for n,(body,g,_) in enumerate(rows):
                file = temp/f"mind-{n}.npz"
                if resume:
                    with np.load(file,allow_pickle=False) as cp:
                        for k,t in enumerate((g.tissue,g.interest)):
                            t.rest[:] = cp[f"rest{k}"]
                            t.active[:] = cp[f"active{k}"]
                        body.rng.bit_generator.state = json.loads(str(cp["body"]))
                        g.rng.bit_generator.state = json.loads(str(cp["gate"]))
                else:
                    np.savez(file,rest0=g.tissue.rest,active0=g.tissue.active,
                             rest1=g.interest.rest,active1=g.interest.active,
                             body=json.dumps(body.rng.bit_generator.state),
                             gate=json.dumps(g.rng.bit_generator.state))
        if i in (0,VISITS):
            for life,tests in zip(lives,probe(rows)):
                life["probes"][str(i)] = tests
        if i<VISITS:
            codes = [p[i] for p in plans]
            cases = [(k%3, (.88,.4) if k//6==0 else (.4,.88)) for k in codes]
            events = batch(rows,texture,cases,[bool((k//3)%2) for k in codes],
                           ["long"]*len(rows),teach=True)
            for life,e in zip(lives,events):
                life["training"].append(e)
    if attempts or any(name.startswith(("pandora.hive","agent_shelf","openai")) for name in sys.modules):
        raise RuntimeError("Disconnection failed")
    file = temp/("tail.json" if resume else "full.json")
    file.write_text(json.dumps(lives,allow_nan=False),encoding="utf8")


def assess(lives):
    out = {}
    for variety in (False,True):
        group = [r for r in lives if r["course"]["variety"]==variety]
        summary = out["change" if variety else "same"] = {}
        for age in ("0",str(VISITS)):
            probes = summary[age] = {}
            for rep in (False,True):
                results = probes["repeated" if rep else "fresh"] = {}
                for arm in ARMS:
                    counts = dict(work=[0]*3,warning=[0]*3,idle=[0]*3)
                    matched,loss,bored = 0,[],[]
                    for r in group:
                        good = r["course"]["useful"]
                        decisions = {}
                        for test in r["probes"][age]:
                            if test["repeated"] != rep:
                                continue
                            e = test[arm]
                            label = "idle" if test["cue"]==2 else ("work" if test["cue"]==good else "warning")
                            key = (label,test["level"])
                            decisions[key] = int(e["delivered"]!=0)
                            counts[label][key[1]] += decisions[key]
                            if label!="idle":
                                loss.append(sum(x*x for x in e["final"]))
                            bored.append(e["after"])
                        matched += int(decisions["work",0] and not decisions["work",2]
                                       and not decisions["warning",0])
                    results[arm] = dict(continue_counts=counts,matched=matched,
                                        physical=round(sum(loss)/len(loss),6),
                                        response_loss=round(sum(bored)/len(bored),6))
    return out


def run(folder,verify):
    from mendel import oriented
    parent=ROOT/"frankenbolt-grain/strip"
    card=json.loads((parent/"genome.json").read_bytes())
    board=oriented.grow(card)
    if board!=json.loads((parent/"board.json").read_bytes()):
        raise ValueError("Changed founder")
    request=dict(request=GOAL,operation="pandora/endurance.py",body="simulated T1 strip",
                 need="Balance delayed relief against strain and loss of stimulation",
                 missing=["learned horizon timing","subjective boredom","physical transfer"])
    with tempfile.TemporaryDirectory() as name:
        temp=Path(name)
        save(temp/"board.json",board)
        for part in ("full","tail"):
            subprocess.run([sys.executable,"-B","-m","pandora.endurance",name,part],cwd=ROOT,check=True)
        lives=json.loads((temp/"full.json").read_bytes())
        tails=json.loads((temp/"tail.json").read_bytes())
        for a,b in zip(lives,tails,strict=True):
            if dict(a,training=a["training"][VISITS//2:],probes={str(VISITS):a["probes"][str(VISITS)]})!=b:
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
        return dict(replayed=verify,restarts=len(lives),final=scores["change"][str(VISITS)]["repeated"]["long"])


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
