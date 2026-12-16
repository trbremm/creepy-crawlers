"""Exact finite replay. Run python -m colony_drift.recalibrate [--save]."""
import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path
from basis import language as L
from colony.method import GATES

HERE = Path(__file__).parent
# A second miss consumes the pending mark and toggles the address.
CELLS = {
    "swap": ["diff", "old", ["both","miss",["either","~mark","fast"]]],
    "mark": ["both","miss",["flip",["either","old","fast"]]]
}
POLICIES = ("frozen", "pooled", "immediate", "twice", "encounters")


def grow():
    program = L.network(CELLS, ["miss","fast"], GATES)
    def play(word):
        runner = L.engine.Runner.from_program(program)
        state = "00"
        for miss, fast in word:
            out = runner.step([(slot,L.engine.value_as(v,t)) for (slot,t),v
                               in zip(program["inputs"].values(), (miss,fast))])
            state = "".join(str(int(x)) for x in out)
        return state
    # Representative paths to each pair of delayed bits, verified from reset.
    paths = [[], [(1,0)], [(1,1)], [(1,1),(1,0)]]
    transitions = {play(path): [[play(path+[(m,f)]) for f in range(2)]
                               for m in range(2)] for path in paths}
    assert len(transitions)==4
    return dict(cells=CELLS,gates=GATES,steps=len(program["steps"]),table=transitions)


def simulate(policy, clock, reversal, kernel, board):
    # State includes two bookkeeping flags invisible to the controller.
    weights = Counter({("00",False,False):1})
    totals = Counter()
    timeline = []
    for i in range(16):
        age = i % 2
        risk = 7 if age ^ (reversal and i>=8) else 1
        new = Counter()
        for (state,ever,corrected), mass in weights.items():
            swap = int(state[0])
            group = "pooled" if policy=="pooled" else "age"
            for changed,t in enumerate(kernel[f"{group},{age},{clock},{swap}"]):
                n = mass * (risk if changed else 8-risk)
                prob = n / 8**(i+1)
                miss = int(t["forecasts"][0]!=t["outcomes"][0])
                after = state
                if policy not in ("frozen","pooled"):
                    # With delayed release two errors can describe one sample.
                    for _ in range(2 if policy=="twice" and t["errors"]==2 else 1):
                        after = board["table"][after][miss][int(policy=="immediate")]
                turned = after[0]!=state[0]
                for key in ("loss","errors","calls"):
                    totals[key] += prob*t[key]
                if i>=8 and not corrected and not swap:
                    totals["untilFirstSwap"] += prob*t["loss"]
                new[after, ever or turned, corrected or (i>=8 and (swap or turned))] += n
        weights = new
        assert sum(weights.values())==8**(i+1)
        timeline.append(round(sum(n for (s,_,_),n in weights.items()
                                  if s[0]=="1")/8**(i+1),6))
    totals["everTurned"] = sum(n for (_,ever,_),n in weights.items() if ever)/8**16
    assert abs(totals["loss"]-4*totals["errors"]-3*totals["calls"])<1e-9
    return dict(**{k:round(v,6) for k,v in totals.items()}, swappedAfter=timeline)


def enumerate_check(clock, reversal):
    # Independent ordered histories for the two-encounter rule.
    # A rare event contradicts the current world's more likely forecast.
    loss = alarms = 0
    for history in range(1<<16):
        mass = 7**(16-history.bit_count())
        flipped = pending = alarm = False
        for i in range(16):
            wrong = bool(history>>i & 1) ^ (reversal and i>=8) ^ flipped
            if wrong:
                loss += mass*4*clock
            if wrong and pending:
                flipped = not flipped
                alarm = True
                pending = False
            else:
                pending = wrong
        alarms += mass*alarm
    return round(loss/8**16,6), round(alarms/8**16,6)


def witness(kernel, board):
    # A rare young change followed by a typical old change. Same world throughout.
    records = {}
    for policy in ("twice", "encounters"):
        state = "00"
        records[policy] = []
        for age in (0,1):
            t = kernel[f"age,{age},2,{state[0]}"][1]
            before = state
            for _ in range(2 if policy=="twice" and t["errors"]==2 else 1):
                state = board["table"][state][int(t["forecasts"][0]!=t["outcomes"][0])][0]
            records[policy].append(dict(before=before,after=state,**t))
    assert [t["loss"] for t in records["twice"]]==[8,8]
    assert [t["loss"] for t in records["encounters"]]==[8,0]
    return records


def study():
    kernel = json.loads(subprocess.check_output(["node",str(HERE/"recalibrate.cjs")],timeout=20))
    first = kernel["age,0,2,0"][1]
    assert first["loss"]==8 and first["forecasts"]=="11"
    board = grow()
    results = {}
    for reversal in (False,True):
        for clock in (1,2):
            rows = {p:simulate(p,clock,reversal,kernel,board) for p in POLICIES}
            r = rows["encounters"]
            assert (r["loss"],r["everTurned"])==enumerate_check(clock,reversal)
            assert rows["frozen"]["loss"]==(32 if reversal else 8)*clock
            assert rows["pooled"]["loss"]==(32 if clock==1 else 48)
            assert rows["twice"]==rows["immediate" if clock==2 else "encounters"]
            name = ("reversed" if reversal else "stable")+str(clock)
            results[name] = rows
            print(name,{p:v["loss"] for p,v in rows.items()},r["everTurned"],r["untilFirstSwap"])
    return dict(first=first,witness=witness(kernel,board),board=board,results=results,kernel=kernel)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--save",action="store_true")
    args = parser.parse_args()
    evidence = study()
    path = HERE/"recalibrate.json"
    if args.save:
        path.write_text(json.dumps(evidence,indent=2)+"\n")
    else:
        assert json.loads(path.read_text())==evidence
