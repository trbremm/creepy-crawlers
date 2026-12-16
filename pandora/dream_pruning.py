"""Run your experiment. Compare dream questions on identical sleeping readers."""
import copy
import json
import sys
import numpy as np
from mendel import dream_pruning
from volumes.dream_pruning import DreamSleeper, DREAMS, unit, additions
from .question_pruning import DIR, OUT, FRESH, FOUNDERS, train, disconnect, restore, quiet, circle, save
from .sleep_compare import background, TOUCH, probe

NEW = tuple((i,i%2) for i in range(1451,1459))
PATH = OUT/"dreams"
ARMS = ("before","full","random_full","questions",*DREAMS)


def frozen(r,c,state):
    # Evaluate 32 matched fluctuations together. Cross-check against the
    # actual single-trial reader below. No learning or action feedback.
    x = background(c["target"])[0]
    pads = [(.9*x,.004),(-x,0.)]+[(.06*np.cos(a),.06*np.sin(a))
                                  for a in (np.arange(12)+.5)*np.pi/6]
    gate = r.gate
    history = gate.stationary.copy()
    keys = []
    for pad in pads:
        history[1] = pad
        for touch in TOUCH[:2]:
            history[0] = touch
            keys.extend(gate.tissue.key(history,m) for m in gate.motors)
    drive = r.axis @ np.array([.9,.2] if c["target"]==0 else [.2,.9])
    pressures = (np.array(keys) @ r.memory[0]).reshape(28,2,-1)*drive
    rng = np.random.default_rng(0)
    rng.bit_generator.state = state
    active = rng.normal(0,.35,(1,32,2,len(drive)))
    for _ in range(2):
        lateral = active @ gate.links.T
        active = np.tanh(pressures[:,None]+.55*lateral-.4*lateral[:,:,::-1])
    request = (active.mean(axis=-1) @ gate.motors)[...,0].reshape(14,2,32)
    pairs = (request[:,0]>0)*2+(request[:,1]>0)
    old = 2 if (c["seed"]%2)^c["swap"]==0 else 1
    return pairs[2:],(pairs[0]==old)&(pairs[1]==3-old),float(np.abs(request).min())


def run(fresh):
    disconnect()
    prior = json.loads((DIR/"results.json").read_bytes())
    card = dream_pruning.write(prior["genome"])
    board = dream_pruning.grow(card)
    records = []
    for seed,target in (NEW if fresh else FOUNDERS+FRESH):
        folder = PATH if fresh else DIR if (seed,target) in FRESH else OUT
        for swap in (0,1):
            file = folder/"checkpoints"/f"{seed}_{swap}_288.npz"
            original,c = restore(board,file,DreamSleeper)
            state = original.gate.rng.bit_generator.state
            q = unit(original.memory[0].T)
            answers = q @ original.memory[0]
            stats = {}
            for arm in ARMS:
                r = copy.deepcopy(original)
                if arm!="before":
                    r = quiet(r,arm,False)
                    assert len(r.rows)==768
                    restarted = quiet(copy.deepcopy(original),arm,True)
                    assert np.array_equal(r.memory,restarted.memory) and np.array_equal(r.rows,restarted.rows)
                ring,good,margin = frozen(r,c,state)
                if arm=="before":
                    baseline,first = ring,good
                if arm=="questions":
                    standard = r.rows
                if not fresh and arm in ("before","full","random_full","questions"):
                    old = prior["records"][len(records)]["arms"][arm]
                    assert old["ring"]==ring.tolist() and old["both"]==int(good.sum())
                    assert old["removed"]==np.setdiff1d(original.rows,r.rows).tolist()
                if not records or margin<1e-10:
                    assert np.array_equal(circle(r,c,state),ring)
                    _,p,_ = probe(r,c,state)
                    assert np.array_equal(good,(p["old"]==2)&(p["recent"]==1))
                matrix = np.vstack((q,additions(q,r.theta,arm))) if arm in DREAMS else q
                s = np.linalg.svd(matrix,compute_uv=False)
                stats[arm] = dict(changed=int((ring!=baseline).sum()),lost=int((first&~good).sum()),
                    gained=int((~first&good).sum()),both=int(good.sum()),rank=int((s>s[0]*1e-12).sum()),
                    ring=ring.tolist(),success=good.tolist(),margin=margin,
                    removed=np.setdiff1d(original.rows,r.rows).tolist(),
                    different=len(np.setdiff1d(r.rows,standard)) if arm in DREAMS else 0,
                    drift=float(np.sqrt(np.mean((q[:,r.rows] @ r.memory[0]-answers)**2))))
            records.append(dict(seed=seed,swap=swap,arms=stats))
            print(seed,swap,[stats[a]["changed"] for a in ARMS],flush=True)
    return dict(genome=card,records=records)


def summary(report):
    print("arm changed lost gained both rank different drift")
    for arm in ARMS:
        rr = [item["arms"][arm] for item in report["records"]]
        print(arm,*(sum(s[k] for s in rr) for k in ("changed","lost","gained","both")),
              *("%.7f"%np.mean([s[k] for s in rr]) for k in ("rank","different","drift")))


if __name__=="__main__":
    if "--train" in sys.argv:
        (PATH/"checkpoints").mkdir(exist_ok=True,parents=True)
        train(PATH/"checkpoints",NEW)
    else:
        fresh = "--previous" not in sys.argv
        report = run(fresh)
        path = PATH/("fresh.json" if fresh else "previous.json")
        if "--check" in sys.argv:
            assert json.loads(path.read_bytes())==report
        else:
            save(path,report)
        summary(report)
