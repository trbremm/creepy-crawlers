"""Read-only Spark II session audit. Print aggregates only."""
import json
import math
import statistics as st
import sys
from itertools import groupby
from pathlib import Path


def audit(folder):
    with (folder/"window-01.jsonl").open(encoding="utf-8") as src:
        rows = [r for r in map(json.loads, src) if r["event"] == "frame"]
    doc = json.loads((folder/"checkpoint.json").read_bytes())
    field = doc["state"]["inquiry"]
    g = doc["genome"]["inquiry"]
    assert field["ticks"] == len(rows)
    start = rows[0]["host_t"]
    print("seconds, frames", rows[-1]["host_t"]-start, len(rows))
    print("collision messages", sum(e["event"] == "collision_detected"
          for r in rows for e in r["events"]))
    print("thump frames", sum(r["intent"]["thump"]["hit"] for r in rows))
    print("motor mean, peak", st.mean(r["motor"] for r in rows), max(r["motor"] for r in rows))
    print("heading steps over 90 degrees", sum(abs((b["angle"]-a["angle"]+180)%360-180)>90
          for a,b in zip(rows,rows[1:])))

    def slow(r):
        return r["mode"] == "open" and r["motor"]>0 and math.hypot(*r["sample"]["velocity"])<.004

    runs = [list(group) for k,group in groupby(rows,slow) if k]
    print("slow frames, longest sampled span and onset", sum(map(len,runs)),
          max(((b[-1]["host_t"]-b[0]["host_t"], b[0]["host_t"]-start) for b in runs), default=None))
    bank, last = {}, {}
    history, errors = [[],[]], [[],[]]
    for r in rows:
        t = r["host_t"]-start
        p, q = r["sample"], r["intent"]["inquiry"]
        cell = tuple(math.floor(z/g["spacing"]+.5) for z in q["xy"])
        slot = tuple(k%g["side"] for k in cell)
        for i,value in enumerate((p["light"],p["ports"]["accelerometer"][2])):
            y = math.tanh((value-field["base"][i])/g["units"][i])
            if bank.get(slot)==cell and t-last[cell]>=10:
                errors[i].append(((q["prior"][i]-y)**2, (st.mean(history[i][-16:])-y)**2))
            history[i].append(y)
        bank[slot],last[cell] = cell,t
    print("addresses visited, retained", len(last),len(bank))
    print("span", [max(axis)-min(axis) for axis in zip(*(r["intent"]["inquiry"]["xy"] for r in rows))])
    print("light below -.99", sum(y<-.99 for y in history[0]))
    for name,e in zip(("light","vertical acceleration"),errors):
        print(name,len(e),"revisits, map and recent MSE", list(map(st.mean,zip(*e))))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
