"""Paired prospective trial. No retuning at evaluation time."""
import json
from pathlib import Path
from .convergence import pupil, exam, split, packets, sizes, session, cases

FOUNDERS = (11,29,47,101,103,107)
ARMS = ("switch","quiet","quiet_hybrid")


def replay(state,row):
    gene=state["gene"]
    start=packets([row],gene,delays=(0,))[0]
    saved=session(gene,[dict(start,count=0)],state)["saved"]
    direct=session(gene,[start],state)["results"][0]
    partial=saved
    replies=[]
    for _ in direct:
        step=session(gene,[dict(observations=[],count=1)],partial)
        replies.extend(step["results"][0])
        partial=step["saved"]
    if replies!=direct:
        raise ValueError("cold recall mismatch")
    return saved,replies


def trial(seed,arm):
    _,groups=split(seed)
    state=pupil(seed,arm,"spread","live")
    report=dict(links=sizes(state),held=exam(state,groups),
                later=exam(state,groups,(2,)),four=exam(state,[cases(4)],(0,))[0],
                cut=exam(state,groups,cut=True))
    if arm!="switch":
        report["held_links"]=exam(state,groups,hold=True)
        other=pupil(seed,arm.replace("quiet","deaf"),"spread","live")
        report["insensitive"]=exam(other,groups)
        report["insensitive_links"]=sizes(other)
    row=groups[1][0]
    wave,replies=replay(state,row)
    report["restart"]=dict(stream=row["observations"],actual=replies,expected=row["answers"])
    return report,wave


def run(folder,seeds=FOUNDERS):
    folder.mkdir(parents=True,exist_ok=True)
    for seed in seeds:
        for arm in ARMS:
            report,saved=trial(seed,arm)
            for name,data in (("trial",report),("wave",saved)):
                with (folder/f"{seed}-{arm}-{name}.json").open("x") as f:
                    f.write(json.dumps(data,separators=(",",":"))+"\n")
            print(seed,arm,[v["whole"] for v in report["held"]],report["four"]["whole"],flush=True)


if __name__=="__main__":
    import sys
    run(Path(sys.argv[1]))
