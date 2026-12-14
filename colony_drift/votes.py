"""Two named witnesses in the original alarm. Python -m colony_drift.votes."""
from collections import Counter
import json
from pathlib import Path
import subprocess
from basis import language as L
from colony.method import GATES
from colony.study import report
from .recalibrate import grow

HERE = Path(__file__).parent
OBS = json.loads((HERE/"passive.json").read_text())
ALARM = grow()["table"]
AGE = json.loads((HERE/"risk.json").read_text())["genomes"]["(1, 7)"]["flip"][0]
LEARN = ["either","old",["diff","a","b"]]


def split_table():
    program = L.network({"different":LEARN},["a","b"], GATES)
    states = {}
    for previous in (0,1):
        for a,b in L.rows(2):
            states[previous,a,b] = list(L.run(program,[(0,previous),(a,b)]))[-1]
    return states


SPLIT = split_table()


AGREE = ["1001","x","y"]
KEEP = report(AGREE, lambda x,y:x==y,"xy")["vector"]


def update(state, seen, errors, rule):
    marked = SPLIT[seen,*errors]
    mode = rule.removeprefix("agree-")
    if mode!=rule and KEEP[2*errors[0]+errors[1]]=="0":
        return state, marked
    two = mode=="two" or (mode=="split" and marked)
    for m in errors[:1+int(two)]:
        state = ALARM[state][m][0]
    return state, marked


def simulate(hist, rule, reversal, reverse_order=False, reader=None):
    # Both replies concern the same age and are committed before any update.
    # Updating on two misses from this batch is the deliberately naive control.
    base = sum(hist.values())
    weights = Counter({("00",0):1})
    timeline = []
    total = 0
    for i in range(16):
        age = i % 2
        flip = int(reversal and i>=8)
        updated = Counter()
        for (state,seen), mass in weights.items():
            address = age ^ int(state[0])
            prediction = 1-int(AGE[address*4+1])
            for bits, count in hist.items():
                if not count:
                    continue
                a,b = [int(x)^age^flip for x in bits[::(-1 if reverse_order else 1)]]
                # Index the *observed* pair of consequences at 000, wire 0.
                pair = OBS["outputs"]["independent"][2*a+b][0]
                errors = [int(reply[1]!=prediction) for reply in pair]
                total += 4*sum(errors)*mass*count*base**(15-i)
                if reader is None:
                    after,next_seen = update(state,seen,errors,rule)
                else:
                    key = "".join(map(str,errors))
                    out = reader[state+str(seen)][key]
                    after,next_seen = out[:2],int(out[2])
                updated[after,next_seen] += mass*count
        weights = updated
        denom = base**(i+1)
        assert sum(weights.values())==denom
        timeline.append(dict(swapped=round(sum(n for (s,_),n in weights.items()
                                              if s[0]=="1")/denom,8),
                             different=round(sum(n for (_,d),n in weights.items()
                                                 if d)/denom,8)))
    return dict(loss=round(total/base**16,8),timeline=timeline)


def study():
    assert json.loads(subprocess.check_output(["node",str(HERE/"witnesses.cjs")]))==OBS
    scores = {}
    h = OBS["hist"]
    mixed = {k:h["shared"][k]+h["independent"][k] for k in h["shared"]}
    for name,hist in dict(h, mixed=mixed).items():
        for reversal in (False,True):
            key = name+("-turn" if reversal else "-same")
            results = {}
            for rule in ("one","two","split","agree-one","agree-two","agree-split"):
                result = simulate(hist,rule,reversal)
                assert simulate(hist,rule,reversal,True)==result
                for i,t in enumerate(result["timeline"],1):
                    assert t["different"]==round(1-((hist["00"]+hist["11"])/sum(hist.values()))**i,8)
                results[rule] = result
            scores[key] = results
            print(key,{k:r["loss"] for k,r in results.items()})
    order = {rule:[update("01",0,errors,rule) for errors in ([1,0],[0,1])]
             for rule in results}
    assert order["two"][0][0][0]!=order["two"][1][0][0]
    for state in ALARM:
        for marked,a,b in L.rows(3):
            for rule in ("agree-one","agree-two","agree-split"):
                assert update(state,marked,[a,b],rule)==update(state,marked,[b,a],rule)
    return dict(agreement=AGREE,order=order,learn=LEARN,split={"".join(map(str,k)):v for k,v in SPLIT.items()},
                scores=scores)


if __name__=="__main__":
    result=study()
    (HERE/"votes.json").write_text(json.dumps(result,indent=2)+"\n")
