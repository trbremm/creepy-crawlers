"""An investigator that can change one bit of its own strategy."""
import json
from itertools import product
from pathlib import Path
from basis import language as L
from .study import port

HERE = Path(__file__).parent
GATES = dict(both="0001", either="0111", flip="10", diff="0110", mux="00110101")
# Reset coverage between strangers, keeping the method bit. A sample is
# committed only after the actual consequence has been returned.
CELLS = {
    "open": ["diff", ["mux","task","z",0], ["mux","task",1,"z"]],
    "wire": ["diff","x","y"],
    "strict": ["either","old",["both","commit",["flip","open"]]],
    "zero": ["either",["both","old",["flip","reset"]],
             ["both",["both","commit","open"],["flip","wire"]]],
    "one": ["either",["both","old",["flip","reset"]],
            ["both",["both","commit","open"],"wire"]],
    "want": ["both",["flip",["mux","wire","zero","one"]],
             ["either",["flip","strict"],"open"]],
    "done": ["both","zero","one"],
}
PINS = ["x","y","z","task","commit","reset"]


def run(cut=False, strict=False):
    cells = dict(CELLS)
    if cut:
        cells["strict"] = 0
    if strict:
        cells["strict"] = 1
    program = L.network(cells, PINS, GATES)
    runner = L.engine.Runner.from_program(program)
    log = []

    def step(bits, task, commit=0, reset=0):
        inputs = [*bits,task,commit,reset]
        outputs = runner.step([(slot,L.engine.value_as(v,t))
                               for (slot,t),v in zip(program["inputs"].values(),inputs)])
        record = dict(zip(program["outputs"],map(int, outputs)))
        log.append(dict(pins=inputs, **record))
        return record

    trials = []
    for task in (0,1):
        # Same menu positions would be a poor cue. Change both order and sink.
        menu = [(0,0,1),(0,1,1),(0,0,0),(0,1,0)] if not task else [
            (1,0,0),(1,1,0),(1,1,1),(1,0,1)]
        step(menu[0],task,reset=1)
        device = port(["10" if not task else "01","x"],"x")
        events = []
        for bits in menu:
            state = step(bits,task)
            if state["want"]:
                reply = device(state["wire"])
                y = (reply & bits[-1]) if task else (reply | bits[-1])
                state = step(bits,task,commit=1)
                events.append([bits,reply,y])
                if state["done"]:
                    break
        trials.append(events)
    return dict(trials=trials,steps=len(program["steps"]),ticks=len(log),log=log)


def paths():
    # A two-cell predictive society. Output on read (0), write on 1.
    genes = [{"mem": ["either","old","a"], "reply": ["both","~mem",["flip","a"]]},
             {"mem": 0, "reply": 0}]
    programs = [L.network(g, ["a"], GATES) for g in genes]

    def response(p, word):
        r = L.engine.Runner.from_program(p)
        slot,t = p["inputs"]["a"]
        return [int(r.step([(slot,L.engine.value_as(b,t))])[1]) for b in word]

    choose = port(json.loads((HERE/"scientist.json").read_text())["tree"])
    records = []
    for actions in [[0],[1],[0,1]]:
        checked = []
        for length in (1,2):
            for word in product(actions, repeat=length):
                forecasts = [response(p,word) for p in programs]
                checked.append([word,forecasts])
                if choose(1,int(forecasts[0]!=forecasts[1]),1):
                    break
            else:
                continue
            break
        records.append(dict(actions=actions,checked=checked,
                            selected=word if forecasts[0]!=forecasts[1] else None))
    return dict(genes=genes,records=records)


def main():
    control = run(cut=True)
    adaptive = run()
    fixed = run(strict=True)
    assert [list(map(len,x["trials"])) for x in (control,adaptive,fixed)] == [
        [4,4],[3,2],[2,2]]
    sequence = paths()
    assert [r["selected"] for r in sequence["records"]] == [None,None,(1,0)]
    result = dict(gates=GATES,cells=CELLS,pins=PINS,cut=control,adaptive=adaptive,
                  fixed=fixed,sequence=sequence)
    (HERE/"method.json").write_text(json.dumps(result,indent=2)+"\n")
    print([(len(t["log"]),t["steps"]) for t in (control,adaptive,fixed)])


if __name__ == "__main__":
    main()
