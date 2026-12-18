"""Aggregate ordinary and paired held histories without counting repeats twice."""
import json
from pathlib import Path

LAB=Path(__file__).resolve().parents[1]/"ouroboros/contact-memory"


def audit(name,folder=LAB,seeds=(11,29,47,101,103,107)):
    rows=[json.loads((folder/f"{seed}-{name}.json").read_bytes()) for seed in seeds]
    for r in rows:
        if r["live"]!=r["immediate"] or r["live"]["trials"]!=16:
            raise ValueError("unmatched delay test")
        if r["transfers"]["full"]!=2*r["both"] or r["transfers"]["older"]>2*r["strict"]:
            raise ValueError("mismatched graft")
    return dict(arm=name,histories=16*len(rows),
                **{k:sum(r[k]["whole"] for r in rows) for k in ("live","neutral","rotate","hold")},
                **{k:sum(r[k] for r in rows) for k in ("matched","both","strict")},
                directed={k:sum(r["transfers"][k] for r in rows) for k in rows[0]["transfers"]})


if __name__=="__main__":
    for arm in ("varied","uniform","ternary","noops","grid","coarse","grid-noops"):
        print(json.dumps(audit(arm)))
