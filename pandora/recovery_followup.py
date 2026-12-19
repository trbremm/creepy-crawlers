"""A returned question from the live Seebug retrofit."""
import json
from pathlib import Path
from .seebug_recovery import train, walk, worker, practice, challenge, targets, old
from .retrofit import compare

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/"ouroboros/seebug-recovery"


def checks(state,rows,reverse):
    with worker(state) as c:
        actual=c(exam=[dict(stream=s,cues=list("KM")) for s in rows])
    return {f"{i}-{k}":a==w for i,(s,answers) in enumerate(zip(rows,actual,strict=True))
            for k,a,w in zip("KM",answers,targets(s,"KM",reverse),strict=True)}


def run(folder):
    def load(name):
        return json.loads((folder/f"{name}.json").read_bytes())
    original=load("later")
    later,events,gates,rewards=train(original,list(practice(32506,2048)),switch=0)
    report=dict(events=events,capped=sum(gates),rewards=sum(rewards),
                walk=walk(later,29,False),comparisons={})
    exams=challenge(32502,21)
    for name,before,after,rows,reverse in (
            ("weak",old(11),load("weak"),exams,True),
            ("stable",old(47),load("stable"),exams,True),
            ("later",original,later,exams,False),
            ("new",original,later,challenge(32507,29),False)):
        report["comparisons"][name]=compare(checks(before,rows,reverse),checks(after,rows,reverse))
    return report,later


if __name__=="__main__":
    import sys
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else LAB
    report,state=run(folder)
    for key,value in (("followup",report),("continued",state)):
        path=folder/f"{key}.json"
        if path.exists():
            if json.loads(path.read_bytes())!=value:
                raise ValueError(f"{key} replay differs")
        else:
            with path.open("x") as f:
                json.dump(value,f,indent=2)
    for k,c in report["comparisons"].items():
        print(k,{a:len(b) for a,b in c.items()})
    print(report["capped"],sum(x["hit"] for x in report["walk"]))
