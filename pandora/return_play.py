"""Replay a recorded inspection history and change the returning sensation."""
import gzip
import json
import numpy as np
from volumes.glands import Glands
from volumes.recurrence import Recurrence, ARMS
from .recurrence import probes, background
from .reinforcers import TOUCH, ROOT


def load():
    root = ROOT/"frankenbolt-return/result"
    return (json.loads((root/"board.json").read_bytes()),
            json.loads(gzip.decompress((root/"lives.json.gz").read_bytes())))


def replay(board,life):
    c = life["course"]
    g = Glands(board,c["seed"]+1100)
    reader = Recurrence(g,c["arm"])
    def advance():
        g.rng.normal(0,.35,(2,len(g.tissue.axis)))
    for _ in range(96):
        advance()
    outcomes = []
    for i,e in enumerate(life["training"]):
        start,before,mid,end,rested = (np.array(e[k]) for k in ("start","before","immediate","final","rested"))
        reader.sense(e["pads"])
        assert reader.ask(TOUCH[e["booth"]],start)==(e["inspect"],e["request"])
        advance()
        g.boredom = e["bored"]
        g.settle(before,mid,end,e["after"],rested)
        outcomes.append((start,rested))
        assert reader.advance(outcomes[i-3] if i>=3 else None)==e["fields"]
        if i==143:
            first = probes(reader,c,np.zeros_like(reader.memory))
        if i==146:
            old = reader.memory.copy()
    old *= .999**141
    assert probes(reader,c,old)==life["return"]
    return reader,old,first


def compare(reader,old,c,scale,offset,keep):
    saved = reader.memory
    state = reader.gate.rng.bit_generator.state
    reader.memory = saved-(1-keep)*old
    reader.sense((scale*background(c["target"])[0],offset))
    needs = np.array([.9,.2] if c["target"]==0 else [.2,.9])
    choices = []
    for j in (c["seed"]%2,1-c["seed"]%2):
        reader.gate.rng.bit_generator.state = state
        choices.append([reader.ask(TOUCH[j],needs)[0] for _ in range(32)])
    reader.gate.rng.bit_generator.state = state
    reader.memory = saved
    return np.array(choices)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm",choices=ARMS,default="combined")
    parser.add_argument("--seed",type=int,choices=(903,906,913,916),default=903)
    parser.add_argument("--check",action="store_true")
    opts = parser.parse_args()
    board,lives = load()
    if opts.check:
        records = {}
        for life in lives:
            c = life["course"]
            reader,old,first = replay(board,life)
            good,bad = np.array(first["exact"])[[c["seed"]%2,1-c["seed"]%2]]
            learned = (good>0)&(bad<=0)
            a,b = compare(reader,old,c,.9,.004,1)
            u,v = compare(reader,old,c,-1,0,1)
            x,y = compare(reader,old,c,.9,.004,0)
            passed = (a>b)&(v>u)&(x<=y)
            info = dict(before=int(learned.sum()),strict=int(passed.sum()),
                        first=bool(passed[0]),both_majority=bool(learned.sum()>16 and passed.sum()>16))
            records.setdefault(c["arm"],{})[c["seed"]] = info
            print(c["arm"],c["seed"],info)
        (ROOT/"frankenbolt-return/history.json").write_text(json.dumps(records,indent=2)+"\n")
        return
    life = next(r for r in lives if r["course"]["arm"]==opts.arm and r["course"]["seed"]==opts.seed)
    reader,old,_ = replay(board,life)
    print("Background multiplier, second pad, old memory fraction. Try .9 .004 1 then .9 .004 0.")
    print("Original 1 0 1. Recent -1 0 1. q exits. Each line restores the same noise.")
    while True:
        try:
            line = input("> ").strip()
            if line=="q":
                return
            x,y,k = map(float,line.split())
            if not (-2<=x<=2 and -.12<=y<=.12 and 0<=k<=1):
                raise ValueError()
        except ValueError:
            print("Ranges -2 to 2, -.12 to .12, 0 to 1.")
            continue
        except EOFError:
            return
        a,b = compare(reader,old,life["course"],x,y,k)
        print(f"Inspections / 32 at original useful booth {a.sum()}, original sham {b.sum()}. "
              f"Only original useful {int((a*(1-b)).sum())}, only recent useful {int((b*(1-a)).sum())}.")


if __name__=="__main__":
    main()
