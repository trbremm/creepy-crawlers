"""Count requested images before scoring the independent exam."""
import json
from pathlib import Path
from statistics import mean

LAB = Path(__file__).resolve().parents[1]/"escher/look"


def study(folder=LAB):
    for seed in (11,29,47):
        plans = json.loads((folder/f"{seed}-requests.json").read_bytes())["plans"]
        trial = json.loads((folder/f"{seed}.json").read_bytes())
        for name,ids in plans.items():
            if len(set(ids))!=len(ids) or not set(ids)<=set(range(24)):
                raise ValueError("invalid exposure IDs")
            if name.startswith("random") and len(ids)!=len(plans["live"]):
                raise ValueError("look budget mismatch")
        for arms in trial["results"].values():
            if set(arms)!=set(plans):
                raise ValueError("missing camera arm")
            for name,row in arms.items():
                ids = set(row["divided"])
                price = dict(free=0,high=.4).get(name,.08)
                if (len(ids)!=600 or len(ids & set(trial["mask"]))!=row["nuisance"]
                        or len(row["errors"])!=12 or row["cost"]!=price*len(plans[name])):
                    raise ValueError("unmatched growth, cost or exam")
        yield plans,trial


def report():
    runs = list(study())
    print("Camera | policy | looks | stripe splits | error | outside | paid loss | teacher and own /12")
    for condition in ("fresh","moving","repeat"):
        for arm in ("live","random","raw","none","all","free","high","cut"):
            rows = [(len(plans[name]),row) for plans,t in runs
                    for name,row in t["results"][condition].items() if name.startswith(arm)]
            print(condition,arm,round(mean(n for n,_ in rows),2),
                  *(round(mean(r[k] for _,r in rows),3)
                    for k in ("nuisance","mean","outside","loss","teacher","own")),sep=" | ")
