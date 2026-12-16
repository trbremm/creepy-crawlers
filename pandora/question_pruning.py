"""Owner request 'Run your next experiment' on the sleeping inspection reader."""
import copy
import json
import sys
import numpy as np
from mendel import question_pruning
from volumes.question_pruning import QuestionSleeper
from .sleep_train import FOUNDERS, OUT, disconnect, board_checked, train
from .sleep_compare import restore, quiet, probe, TOUCH, save

FRESH = ((1321,0),(1322,0),(1323,1),(1324,1))
DIR = OUT/"questions"
ARMS = ("before","full","random_full","questions","shift")


def circle(reader,c,state):
    needs = np.array([.9,.2] if c["target"]==0 else [.2,.9])
    pairs = []
    for angle in (np.arange(12)+.5)*np.pi/6:
        reader.sense((.06*np.cos(angle),.06*np.sin(angle)))
        choices = []
        for j in (0,1):
            reader.gate.rng.bit_generator.state = state
            choices.append([reader.ask(TOUCH[j],needs)[0] for _ in range(32)])
        pairs.append(2*np.array(choices[0])+choices[1])
    return np.array(pairs)


def run():
    disconnect()
    base,_ = board_checked()
    prior = json.loads((OUT/"late.json").read_bytes())
    card = question_pruning.write(prior["genome"])
    board = question_pruning.grow(card)
    assert {k:v for k,v in board.items() if k!="quiet"}==base
    records = []
    for seed,target in FOUNDERS+FRESH:
        fresh = (seed,target) in FRESH
        for swap in (0,1):
            file = (DIR if fresh else OUT)/"checkpoints"/f"{seed}_{swap}_288.npz"
            original,c = restore(board,file,QuestionSleeper)
            state = original.gate.rng.bit_generator.state
            source = original.memory[0]
            questions = source.T/np.maximum(np.linalg.norm(source,axis=0)[:,None],1e-12)
            answer = questions @ source
            results = {}
            for arm in ARMS:
                r = copy.deepcopy(original)
                if arm!="before":
                    r = quiet(r,arm,False)
                    restarted = quiet(copy.deepcopy(original),arm,True)
                    assert np.array_equal(r.memory,restarted.memory)
                    assert np.array_equal(r.rows,restarted.rows) and len(r.rows)==768
                stats,pairs,forecast = probe(r,c,state)
                if not fresh and arm in ("before","full","random_full"):
                    previous = prior["records"][len(records)]["arms"][arm]
                    assert stats["requests"]==previous["requests"]
                ring = circle(r,c,state)
                good = (pairs["old"]==2)&(pairs["recent"]==1)
                if arm=="before":
                    baseline,success,first = ring,good,forecast
                if arm=="full":
                    magnitude = r.rows
                q = questions[:,r.rows]
                def drift(matrix):
                    return float(np.sqrt(np.mean((answer-q @ matrix)**2)))
                stats.update(ring=ring.tolist(),changed=int((ring!=baseline).sum()),
                    lost=int((success&~good).sum()),gained=int((~success&good).sum()),
                    cut_error=drift(source[r.rows]),sleep_error=drift(r.memory[0]),
                    forecast_error=float(np.sqrt(np.mean((forecast-first)**2))),
                    removed=np.setdiff1d(original.rows,r.rows).tolist(),
                    replacements=0 if arm=="before" else len(np.setdiff1d(r.rows,magnitude)))
                results[arm] = stats
            records.append(dict(seed=seed,swap=swap,fresh=fresh,arms=results))
            print(seed,swap,[results[a]["changed"] for a in ARMS],flush=True)
    return dict(genome=card,records=records)


def summary(report):
    for fresh in (False,True):
        group = [r for r in report["records"] if r["fresh"]==fresh]
        print("Fresh" if fresh else "Previous",len(group),"histories")
        print("method changed both lost gained cut_error sleep_error forecast_error replacements")
        for arm in ARMS:
            rr = [item["arms"][arm] for item in group]
            print(arm,*(sum(s[k] for s in rr) for k in ("changed","both","lost","gained")),
                  *("%.8f"%np.mean([s[k] for s in rr]) for k in
                    ("cut_error","sleep_error","forecast_error","replacements")))


if __name__=="__main__":
    if "--train" in sys.argv:
        (DIR/"checkpoints").mkdir(exist_ok=True,parents=True)
        train(DIR/"checkpoints",FRESH)
    else:
        report = run()
        path = DIR/"results.json"
        if "--check" in sys.argv:
            assert json.loads(path.read_bytes())==report
        else:
            save(path,report)
        summary(report)
