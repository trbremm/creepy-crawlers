"""Pandora's T1 material work order, outside the inference worker."""
import json
from pathlib import Path
import subprocess
import sys
import hashlib

from . import creature, pipeline, t1, want_contract, workbench

OP = "pandora/strain.py"
FILES = (OP,"pandora/strain_lab.py","volumes/material.py","volumes/export_material.py",
         "library/fieldpart.py","volumes/t1_geometry.json","mendel/material.py")


def suppliers():
    return {**pipeline.sources(), **{f:hashlib.sha256((creature.ROOT/f).read_bytes()).hexdigest()
                                    for f in FILES}}


def inputs(source):
    card, rows = want_contract.body(source)
    if [r["id"] for r in rows] != list(range(12,19)):
        raise ValueError("Expected saved T1 sessions 12 through 18")
    batch = []
    for row in rows:
        _,_,raw = workbench.recording(row["id"])
        events = list(map(json.loads,raw.splitlines()))
        active = {r["frame"] for r in events if r["event"]=="command" and r["motor"]}
        samples = [r for r in events if r["event"]=="sample"]
        start = next((i for i,s in enumerate(samples) if s["frame"] in active),0)
        times = [s["host_t"] for s in samples[start:start+13]]
        packets = [dict(increment=p["increment"],dt=y-x)
                   for p,x,y in zip(row["packets"][:12],times[:-1],times[1:],strict=True)]
        batch.append(dict(id=row["id"],packets=packets))
    return card,batch


def experiment(ctx):
    card, batch = inputs(ctx["source"])
    proc = subprocess.run([sys.executable,"-B","-m","pandora.strain_lab"],
                          cwd=creature.ROOT,input=json.dumps(batch).encode(),
                          stdout=subprocess.PIPE,check=True,timeout=180)
    results = json.loads(proc.stdout)
    rolls = {r["id"] for r in card["records"] if r["choice"] != "wait"}
    counts = [sum(r["passed"] for r in s["rows"] if r["id"] in rolls) for s in results]
    passed = len(rolls)==5 and len(counts)==3 and min(counts)>=4
    evidence = dict(rolls_passed=counts, material_screen=passed, release=False, autonomous=False,
                    status="seeking help",source="external timed pulse",
                    next_port="local discrepancy release" if passed else "elastic eligibility",
                    question=("Can live field activity supply the delayed modulation?"
                              if passed else "Which active strains reach the receptor site?"))
    return dict(body=card,packets=batch,results=results,evidence=evidence)


def verify(folder):
    ctx = pipeline.read(folder,"request")
    if ctx["operation"] != OP or ctx["sources"] != suppliers():
        raise ValueError("Changed material suppliers")
    data = experiment(ctx)
    for k,v in data.items():
        if pipeline.read(folder,k) != v:
            raise ValueError("Changed "+k)
    receipt = dict(digest=creature.digest([ctx,data]),**data["evidence"])
    if pipeline.read(folder,"verified") != receipt:
        raise ValueError("Changed material receipt")
    return receipt


def grow(goal,out):
    if not goal.strip():
        raise ValueError("Missing original goal")
    source = t1.history()
    source["records"] = [r for r in source["records"] if 12<=r["id"]<=18]
    folder = Path(out)
    folder.mkdir(parents=True,exist_ok=False)
    ctx = dict(operation=OP,request=goal,source=source,sources=suppliers(),
               test="Rest lengths alone change a cold probe after a delayed pulse",
               constraints="isolated material only, no motors or behavioural credit")
    pipeline.save(folder,"request",ctx)
    data = experiment(ctx)
    for k,v in data.items():
        pipeline.save(folder,k,v)
    receipt = dict(digest=creature.digest([ctx,data]),**data["evidence"])
    pipeline.save(folder,"verified",receipt)
    verify(folder)
    ids = pipeline.publish(folder,ctx,data["evidence"],receipt["digest"])
    pipeline.save(folder,"needs",ids)
    return dict(**receipt,**ids)
