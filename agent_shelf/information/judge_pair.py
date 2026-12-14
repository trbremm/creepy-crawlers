"""Run one School 7 decision without evaluating unseen alternatives first."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
import judge as j
from diagnose_pair import describe


def observe(group,seed,n):
    request=dict(parents=group,phase="pair",seed=seed,count=n)
    return np.array(json.loads(subprocess.check_output(
        ["node",str(j.HOME/"judge.cjs")],input=json.dumps(request).encode())))


def decision(before,changed,seed,reader,policy):
    traces=np.array(json.loads(j.d.node("read",[before,changed])))
    if np.array_equal(*traces):
        raise ValueError("Identical traces, outside the single-change school")
    diag,x=j.read_traces(traces[:1],traces[1:])
    signed=int(diag[0])
    first=observe([before,changed],seed,1).T
    meals=policy=="simple"
    trees=json.loads((j.ROOT/f"reader{reader}.json").read_text())["meals" if meals else "full"]
    features=j.inputs(dict(first=first,x=x),meals)
    c=j.choose(j.predict(trees,features))
    route=int(c["direct" if policy!="full" else "first"][0])
    def candidate(action):
        if action==0:
            return changed
        return json.loads(j.d.node("apply",[changed],signed^int(action==1)))
    pilot=None
    action=route
    if route==3:
        pilot=observe([candidate(i) for i in range(3)],seed+1,6)
        action=int(j.inspect(pilot[None])[0])
    return dict(id="proposal",g=candidate(action),reader=reader,policy=policy,scene=seed,
                diagnosis=describe(signed),first=first[0].tolist(),
                response=j.NAMES[route],pilot=None if pilot is None else pilot.sum(1).tolist(),
                final=j.NAMES[action],cost=float(j.EDIT[action]+j.COST*(route==3)))


def witness():
    data,raw,plans=j.evidence(j.ROOT)
    parents=j.parents(j.TEST)
    records=[]
    for i in (277,349):
        before=parents[i//8]
        changed=json.loads(j.d.node("apply",[before],i%8))
        records.extend([dict(id=f"{i}-before",g=before),dict(id=f"{i}-changed",g=changed)])
        seed=j.TEST*10000+i*10
        print("row",i,"scene",seed,"fresh parent, keep, repair, extend",raw[i])
        for plan in plans:
            result=decision(before,changed,seed,plan["seed"],"full")
            assert result["response"]==j.NAMES[plan["full"]["first"][i]]
            assert result["final"]==j.NAMES[plan["full"]["action"][i]]
            assert result["first"]==data["first"][i].tolist()
            print({k:v for k,v in result.items() if k not in ("id","g","policy","scene")})
    path=j.ROOT/"witness.json"
    if path.exists():
        assert records==json.loads(path.read_text())
    else:
        j.save(path,records)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pair",nargs=4,metavar=("JSON","BEFORE_ID","CHANGED_ID","NEW_FILE"))
    cli.add_argument("--scene",type=int,default=101990000)
    cli.add_argument("--reader",type=int,choices=j.TRAIN,default=10129)
    cli.add_argument("--policy",choices=("full","direct","simple"),default="full")
    args=cli.parse_args()
    if args.pair:
        file,ref,after,out=args.pair
        records={str(r["id"]):r["g"] for r in json.loads(Path(file).read_text())}
        result=decision(records[ref],records[after],args.scene,args.reader,args.policy)
        j.save(Path(out),[result])
        print({k:v for k,v in result.items() if k!="g"})
    else:
        witness()
