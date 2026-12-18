"""Practice a fourth edit without buying additional feedback."""
import json
from pathlib import Path
import random

from .convergence import cases, split, packets, session, sizes, exam
from .convergence_report import LAB


def curriculum(seed):
    train,earlier=split(seed)
    deeper=cases(4)
    random.Random(seed+12000).shuffle(deeper)
    return train[:24]+train[48:112]+deeper[:60], (*earlier,deeper[60:])


def run(seed,arm,folder):
    original=json.loads((LAB/f"{seed}-{arm}-wave.json").read_bytes())
    gene=original["gene"]
    lessons,held=curriculum(seed)
    rows=packets(lessons,gene,teach=True)
    if sum(r["count"] for r in rows)!=gene["interval"]:
        raise ValueError("unmatched practice")
    # Same birth for the two curricula. Original saved wave resets on each test.
    trained=session(gene,rows)["saved"]
    result={}
    for name,p in (("original",original),("extended",trained)):
        scores=exam(p,held)
        result[name]=dict(links=sizes(p),scores=scores)
        print(seed,arm,name,[s["whole"] for s in scores],flush=True)
    folder.mkdir(parents=True,exist_ok=True)
    for name,d in (("report",result),("pupil",trained)):
        with (folder/f"{seed}-{arm}-{name}.json").open("x") as f:
            f.write(json.dumps(d,separators=(",",":"))+"\n")


if __name__=="__main__":
    import sys
    for seed in (11,29,47,101,103,107):
        for arm in ("switch","quiet"):
            run(seed,arm,Path(sys.argv[1]))
