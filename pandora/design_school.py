"""Offline selection of validated recipes. Each world gets fresh tissue."""
import json
from pathlib import Path
import numpy as np
from mendel import design_school as mendel
from volumes.design_school import Junction
from .composition import ROOT,learn,twin

GOAL='This is very exciting. Yesterday we we trying to find emergence in a puristic way. Now I want to use those lessons to improve our procedural design of the brain, no purism needed. "by design" is our new "handwritten" shelf part. Let\'s learn how to grow the design process'
SHELF=ROOT/"frankenbolt-horizon/slip"
TEST=list(range(201,213))


def evaluate(card,cases,control="full"):
    board=mendel.grow(card)
    predictions=[]
    errors={"ordinary":[],"slip":[]}
    for case in cases:
        d,m=case["drift"],case["motor"]
        probes=[(x["h"],y["u"]) for x in d for y in m]
        test=[2,3,6,7]
        train=[0,1,4,5]
        base=learn(board,"local",card["width"],d,m,case["seed"])
        net=Junction(board)
        for i,j in zip(train,train if control!="shift" else train[1:]+train[:1]):
            net.experience(*probes[i],np.array(case["hidden"][j])-base[j])
        copy=Junction(board)
        copy.rest[:]=net.rest.tolist()
        y=[]
        for i in test:
            delta=copy.predict(*probes[i])
            np.testing.assert_array_equal(delta,net.predict(*probes[i]))
            v=base[i]+delta
            if control=="addition":
                v=np.add(d[i//2]["y"],m[i%2]["y"])
            if control=="drift":
                v=np.array(d[i//2]["y"])
            y.append(v)
        error=np.array(y)-np.array(case["hidden"])[test]
        errors["ordinary" if case["traction"]==2.4 else "slip"].append(float(np.mean(np.sum(error**2,axis=1))))
        predictions.append(np.array(y).tolist())
    return dict(rmse={k:float(np.sqrt(np.mean(v))) for k,v in errors.items()},mse=errors,output=predictions)


def run(folder,verify=False):
    def check(name,value):
        path=folder/(name+".json")
        if verify:
            if json.loads(path.read_bytes())!=value:
                raise ValueError(path)
        else:
            path.write_text(json.dumps(value,indent=2,allow_nan=False))
    check("request",dict(request=GOAL,operation="pandora/design_school.py",development=list(range(101,113)),
                         test=TEST,body="Horizon isolated prediction school"))
    cases=json.loads((SHELF/"trials.json").read_bytes())
    original=mendel.write(json.loads((SHELF/"genome.json").read_bytes()))
    parent=original
    baseline=evaluate(parent,cases)["rmse"]
    history=[dict(stage="founder",recipe={k:v for k,v in parent.items() if k!="parent"},rmse=baseline)]
    for stage in ("material","junction"):
        choices=[]
        for child in mendel.children(parent,stage):
            result=evaluate(child,cases)["rmse"]
            passed=result["ordinary"]<=baseline["ordinary"] and result["slip"]<baseline["slip"]
            item=dict(stage=stage,recipe={k:v for k,v in child.items() if k!="parent"},
                      rmse=result,passed=passed,selected=False)
            history.append(item)
            if passed:
                choices.append((child,item))
        if choices:
            parent,winner=min(choices,key=lambda p:p[1]["rmse"]["slip"])
            winner["selected"]=True
            baseline=winner["rmse"]
        if stage=="material":
            material=parent
    check("lineage",history)
    check("genome",parent)
    board=mendel.grow(parent)
    fresh=twin(board,warm=2,seeds=TEST)
    check("worlds",fresh)
    junction=parent if parent["frame"]!="none" else dict(parent,frame="surface",order=1)
    records={name:evaluate(card,fresh,mode) for name,card,mode in [
        ("founder",original,"full"),("material",material,"full"),("selected",parent,"full"),
        ("junction_probe",junction,"full"),("shifted_probe",junction,"shift"),
        ("addition",original,"addition"),("drift",original,"drift")]}
    check("predictions",records)
    summary={k:r["rmse"] for k,r in records.items()}
    wins={k:sum(a<b for a,b in zip(records["selected"]["mse"][k],records["founder"]["mse"][k]))
          for k in ("ordinary","slip")}
    result=dict(selected=board["design"],fresh=summary,wins=wins)
    check("results",result)
    return dict(replayed=verify,results=result)


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
