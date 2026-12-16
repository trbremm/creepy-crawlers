"""Exploratory replay only. Let the explorer choose the operation as well."""
from pathlib import Path
import json
import numpy as np


def read(name):
    return json.loads(Path(__file__).with_name(name+".json").read_bytes())


def select(panel):
    menu = [(o["edit"],side) for o in panel["options"] for side in (0,1)]
    def forecast(name,pair):
        j,side = pair
        option = next(o for o in panel["options"] if o["edit"]==j)
        return np.mean(option["predictions"][name][side])
    return menu,{k:min(menu,key=lambda pair:forecast(k,pair))
                 for k in ("imagine","historical","cycled","without_context")}


output = {}
for task in ("motion","memory"):
    panels = read("imagine-plan-"+task)
    choices = list(map(select,panels))
    table = np.array(read("imagine-scores-"+task))
    rows = []
    for n,(p,(menu,picks)) in enumerate(zip(panels,choices,strict=True)):
        prefix = [(i,j) for i,j,_ in p["prefix"]]
        def score(pair):
            edit,side = pair
            cell = ((p["material"],0)[side],edit)
            assert cell not in prefix
            child = min(prefix+[cell],key=lambda c:(table[n][c].mean(),c))
            return float(table[12+n][child].mean())
        scores = {k:score(pair) for k,pair in picks.items()}
        scores["uniform_menu"] = float(np.mean(list(map(score,menu))))
        rows.append(dict(picks=picks,scores=scores))
    output[task] = rows
    for name in rows[0]["scores"]:
        values = np.array([r["scores"][name] for r in rows])
        diff = np.array([r["scores"]["imagine"] for r in rows])-values
        print(task,name,round(values.mean(),4),sum(diff < -1e-12),sum(abs(diff)<=1e-12),sum(diff>1e-12))

if __name__=="__main__":
    import sys
    if "--verify" in sys.argv:
        assert json.loads(json.dumps(output))==read("imagine-menu")
    else:
        with Path(__file__).with_name("imagine-menu.json").open("x") as f:
            json.dump(output,f,indent=2)
