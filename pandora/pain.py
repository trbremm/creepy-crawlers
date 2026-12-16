"""Pandora: can a transient bodily warning justify reopening a learned act?"""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from .grain import ROOT, crossing, checkpoint, save

GOAL = "Let's give Frankenbolt pain. Can he learn when to interrupt an abstraction and when to trust it enough to carry on? Btw is any of this considering the resonant volumes research?"
ARMS = ("live","always","never","trace","empty","restore")
MODES = ("RG","GR","plain")


def trial(body, alarm, side, need, order, danger, release, strength, arm="live", teach=False, world="strip"):
    import numpy as np
    # Only the strip knows which contact predicts a change.
    loaded = order == danger and world != "sham"
    reversed_strip = loaded and world == "strip"
    needs = np.array([.90,.20] if need==0 else [.20,.90])
    body.start()
    launch = body.launch(needs,side)
    if launch["span"] != 9:
        raise RuntimeError("Foundation did not recall nine ticks")
    command = launch["request"]
    action = int(np.sign(command[0]))
    first = action
    a,b = (strength,0.),(0.,strength)
    mid = (strength/2,strength/2)
    wave = [mid, a if order==0 else b, b if order==0 else a, mid]
    reopen = None
    hurt = 0
    gate = None
    for tick in range(9):
        local = -side if reversed_strip and tick>=release else side
        pads = wave[tick-release+4] if release-4 <= tick < release else (0.,0.)
        choice = alarm.pressure(pads, needs, arm)
        if choice is not None:
            if gate is not None or tick != release:
                raise RuntimeError("Unexpected pressure release")
            gate = choice
            prior = needs.copy()
            interrupt = {"always":1, "never":0}.get(arm, gate["interrupt"])
            if interrupt:
                # The local slope only reaches the motor field after reopening.
                command = body.impulse(needs,local).tolist()
                action = int(np.sign(command[0]))
                reopen = dict(request=command,allowed=action,delivered=action)
                needs += .09
        change = .035*local*action
        needs -= np.array([change,-change])
        # In the straight-track follow-up the load is released by breaking contact.
        if loaded and tick>=release and (action == first if reversed_strip else reopen is None):
            needs += .045
            hurt += 1
    if gate is None:
        raise RuntimeError("Missing release")
    if teach:
        alarm.observe(prior,interrupt,needs)
    return dict(order=order,release=release,strength=strength,launch=launch,
                allowed=first,delivered=first,gate=gate,reopen=reopen,hurt=hurt,
                prior=prior.tolist(),final=needs.tolist())


def probe(body, alarm, side, need, danger, world):
    bs, gs = body.rng.bit_generator.state, alarm.rng.bit_generator.state
    tests = []
    for release,strength in ((4,.95),(6,1.05)):
        for order in (0,1):
            block = {}
            for arm in ARMS:
                body.rng.bit_generator.state = bs
                alarm.rng.bit_generator.state = gs
                block[arm] = trial(body,alarm,side,need,order,danger,release,strength,arm,world=world)
            if block["live"] != block["restore"]:
                raise RuntimeError("Probe contamination")
            tests.append(block)
    body.rng.bit_generator.state = bs
    alarm.rng.bit_generator.state = gs
    return tests


def worker(folder, restore, world):
    blocked = []

    def guard(event,args):
        if event.startswith(("socket.","subprocess.","os.system")):
            blocked.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    import numpy as np
    from volumes.grain import Grain
    from volumes.pain import Alarm
    board = json.loads((folder/"board.json").read_bytes())
    original = json.loads(gzip.decompress((ROOT/"frankenbolt-grain/strip/traces.json.gz").read_bytes()))
    courses = [r for r in original if r["length"]==9 and r["mode"]=="live"]
    results = []
    for r in courses:
        side, need, seed = r["side"],r["need"],r["seed"]
        body = Grain(board,seed)
        base = folder/f"route-{seed}-{side}.npz"
        if restore:
            checkpoint(base,body,True)
        else:
            for i in range(10):
                if crossing(body,9,9,side,need,"live") != r["runs"][i]:
                    raise RuntimeError("Prior live behavior differs")
            checkpoint(base,body,False)
        start = body.rng.bit_generator.state
        order_rng = np.random.default_rng(seed+300)
        schedule = [int(o) for _ in range(32) for o in order_rng.permutation(2)]
        for mode in MODES:
            for initial in (0,1):
                body.rng.bit_generator.state = start
                alarm = Alarm(board,seed+700,mode)
                file = folder/f"{seed}-{side}-{mode}-{initial}.npz"
                if restore:
                    with np.load(file,allow_pickle=False) as cp:
                        alarm.tissue.rest[:] = cp["rest"]
                        alarm.tissue.active[:] = cp["active"]
                        alarm.rng.bit_generator.state = json.loads(str(cp["gate"]))
                        body.rng.bit_generator.state = json.loads(str(cp["motor"]))
                practice, probes = [], {}
                for i in range(32 if restore else 0,65):
                    if i==32 and not restore:
                        np.savez(file,rest=alarm.tissue.rest,active=alarm.tissue.active,
                                 gate=json.dumps(alarm.rng.bit_generator.state),
                                 motor=json.dumps(body.rng.bit_generator.state))
                    if i in (0,32,64):
                        probes[str(i)] = probe(body,alarm,side,need,initial if i<=32 else 1-initial,world)
                    if i<64:
                        danger = initial if i<32 else 1-initial
                        practice.append(trial(body,alarm,side,need,schedule[i],danger,5,1.,teach=True,world=world))
                results.append(dict(seed=seed,side=side,need=need,initial=initial,mode=mode,
                                    practice=practice,probes=probes))
    if blocked or any(k.startswith(("agent_shelf","pandora.hive","openai")) for k in sys.modules):
        raise RuntimeError("Disconnection failed")
    save(folder/("tail.json" if restore else "all.json"),results)


def score(rows, world):
    results = {}
    for mode in MODES:
        group = [r for r in rows if r["mode"]==mode]
        report = results[mode] = {}
        for age in ("0","32","64"):
            stats = report[age] = {}
            for arm in ARMS:
                finals = []
                hits = false = pain = pairs = 0
                for r in group:
                    danger = 1-r["initial"] if age=="64" else r["initial"]
                    ok = []
                    for block in r["probes"][age]:
                        t = block[arm]
                        risk = world != "sham" and t["order"]==danger
                        stop = t["reopen"] is not None
                        hits += int(risk and stop)
                        false += int(not risk and stop)
                        ok.append(stop==risk)
                        pain += t["hurt"]
                        finals.append(t["final"][r["need"]])
                    pairs += int(all(ok))
                stats[arm] = dict(hits=hits,false=false,complete=pairs,hurt=pain,
                                  remaining=round(sum(finals)/len(finals),6))
    return results


def run(folder,verify,world="strip"):
    from mendel import oriented
    parent = ROOT/"frankenbolt-grain/strip"
    card = json.loads((parent/"genome.json").read_bytes())
    board = oriented.grow(card)
    if board != json.loads((parent/"board.json").read_bytes()):
        raise ValueError("Founder differs")
    request = dict(request=GOAL,operation="pandora/pain.py",body="simulated T1 strip",
                   need="Interrupt a harmful commitment without abandoning safe ones",
                   mechanism="learn consequences at pressure release",
                   missing=["continuous interruption timing","physical pain sensor","shared-medium resonance"])
    if world != "strip":
        request.update(operation="pandora/pain_load.py",world=world)
    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        save(temp/"board.json",board)
        for part in ("all","tail"):
            subprocess.run([sys.executable,"-B","-m","pandora.pain",name,part,world],cwd=ROOT,check=True)
        rows = json.loads((temp/"all.json").read_bytes())
        tails = json.loads((temp/"tail.json").read_bytes())
        for original,tail in zip(rows,tails,strict=True):
            expected = dict(original,practice=original["practice"][32:],
                            probes={k:v for k,v in original["probes"].items() if k!="0"})
            if expected != tail:
                raise RuntimeError("Restart mismatch")
        scores = score(rows,world)
        for key,value in (("request",request),("genome",card),("board",board),("results",scores)):
            path = folder/(key+".json")
            if verify:
                if json.loads(path.read_bytes()) != value:
                    raise ValueError(path)
            else:
                save(path,value)
        archive = folder/"lives.json.gz"
        if verify:
            if json.loads(gzip.decompress(archive.read_bytes())) != rows:
                raise ValueError(archive)
        else:
            archive.write_bytes(gzip.compress(json.dumps(rows,allow_nan=False).encode(),mtime=0))
        return dict(replayed=verify,restarts=len(rows),scores={k:[a["live"] for a in v.values()]
                                                               for k,v in scores.items()})


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False)


def verify(folder):
    return run(Path(folder),True)


if __name__=="__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail",sys.argv[3])
