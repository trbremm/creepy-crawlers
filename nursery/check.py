"""Run with python -m nursery.check. No radio. Disposable individuals only."""
from copy import deepcopy
import json
from pathlib import Path
import random
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory

from sphero import light_compass
from . import store, life


def cli(*args):
    return json.loads(subprocess.check_output([sys.executable,"-m","nursery",*map(str,args)]))


def train(home, slope, rng):
    store.create(home,rng)
    for _ in range(16):
        store.step(home,opt=dict(slope=slope))
    store.step(home,"shadow")
    for _ in range(8):
        store.step(home,opt=dict(slope=slope))
    result = store.view(home)["shadow"]
    assert result["eligible"]
    store.step(home,"activate")
    return result


def trials(s, slope):
    # Fork the same carriage, position, noise and clock for each sign. Re-anchor
    # the last light reading to the test gradient before asking either question.
    scores = {k:[] for k in ("intact","swapped","cold","pooled","delayed","mean8")}
    cmds = [(i,a) for i in range(-4,5) for a in (-1,1)]
    random.Random(s["rng"]).shuffle(cmds)
    for i,a in cmds:
        fork = deepcopy(s)
        fork["plant"][0] = i/100
        first = fork["light"] = 300+slope*i*15
        row = life.tick(fork,dict(request=a,slope=slope))
        assert row["accepted"] == a and abs(row["x"])<12
        diff = row["delta"]
        p = row["prediction"]
        forecasts = [p,life.forecast("signed",s["memory"],-a),0,
                     s["previous"]["memory"]["all"][1]]
        for k,f in zip(scores,forecasts):
            scores[k].append(abs(f-diff))
        scores["delayed"].append(abs(p))  # holding the old reading yields zero change
        scores["mean8"].append(abs(p-(mean(r["light"] for r in row["raw"])-first)))
    return {k:round(mean(v),5) for k,v in scores.items()}


def reject(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("Expected refusal")


def experiment(root):
    a,b,c = (root/name for name in "abc")
    result = dict(shadow=train(a,1,17),reverse_shadow=train(b,-1,17))
    result["first_difference"] = store.compare(a,b)["first_different_common_frame"]
    start = cli("inspect",a)
    snap = Path(store.checkpoint(a))
    partial = snap.with_suffix(".partial")
    partial.write_bytes(snap.read_bytes()[:101])
    reject(lambda:store.recover(a,partial,c))
    store.recover(a,snap,c)
    ref = store.step(c)
    actual = cli("simulate",a,"--steps",1)
    assert actual == ref and start["id"] == cli("inspect",a)["id"]
    result["restart"] = {k:actual[k] for k in ("age","prediction","light","delta","error")}
    result["normal"],result["reversed"] = trials(start,1),trials(start,-1)
    assert result["normal"]["intact"] < 1 and result["reversed"]["intact"] > 40
    result["sibling_in_A"] = trials(cli("inspect",b),1)
    assert result["sibling_in_A"]["swapped"]<1
    organ = root/"transfer.json"
    cli("export",a,organ)
    for slope in (1,-1):
        home = root/f"receiver{slope}"
        child = cli("inherit",a,home)
        assert child["id"]!=start["id"] and child["age"]==0 and child["parent"]["id"]==start["id"]
        for _ in range(16):
            store.step(home,opt=dict(slope=slope))
        cli("offer",home,organ)
        for _ in range(8):
            store.step(home,opt=dict(slope=slope,request=(1 if _%2 else -1)))
        score = store.view(home)["shadow"]
        result[f"transfer_{slope}"]=score
        if slope==1:
            store.step(home,"activate")
            assert store.registry(home)[0]["source"].startswith(start["id"])
        else:
            reject(lambda:store.step(home,"activate"))
            store.step(home,"retire")
        store.replay(home)
    store.step(a,"restore")
    assert store.view(a)["active"]=="pooled"
    prev = store.view(a)
    reject(lambda:store.step(a,"shadow",packet={"op":"drive"}))
    assert store.view(a)==prev
    for reason in ("expired","offline","passive"):
        row = store.step(a,opt={reason:True})
        assert row["requested"] and row["accepted"]==0 and row["reason"]==reason
        assert all(r["motor"]==0 for r in row["raw"])
    row = store.step(a,opt=dict(blocked=True))
    assert row["accepted"] and row["x"]==store.view(a)["history"][-2]["x"]
    assert store.step(a,opt=dict(missing=True))["error"] is None
    assert store.step(a)["error"] is None
    result["journal"] = store.replay(a)["verified"]
    # Crash a writer after inserting a valid row but before commit.
    code = """from nursery.store import *
import os
with session(Path(sys.argv[1]),True) as (db,s):
    save(db,s,'incomplete','')
    os._exit(23)"""
    assert subprocess.run([sys.executable,"-c",code,str(a)]).returncode==23
    assert store.replay(a)["verified"]==result["journal"]
    demo = root/"demo.jsonl"
    with demo.open("w") as stream:
        light_compass.demo(stream)
    rec = root/"record"
    store.create(rec)
    result["recording"]=store.episode(rec,path=demo)
    assert store.view(rec)["physical_ms"]==0 and store.replay(rec)["age"]==120
    reject(lambda:store.step(rec))
    for rng in (31,56):
        other = root/str(rng)
        train(other,1,rng)
        result[str(rng)] = trials(cli("inspect",other),1)
    return result


if __name__=="__main__":
    with TemporaryDirectory() as folder:
        print(json.dumps(experiment(Path(folder)),indent=2))
