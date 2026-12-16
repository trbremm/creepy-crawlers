"""Matched exposure and retrieval histories, tested on rest-only transplants."""
import gzip,json
from pathlib import Path
import numpy as np
from mendel import recollection
from volumes.recollection import Observer,Recollection
from volumes.stem_echo import Echo
from .octet_roll import ROOT,save
from .lobes import SEEDS

GOAL="Run it"
PARENT=ROOT/"frankenbolt-echo"


def transplant(board,observer):
    fresh=Observer(board)
    fresh.sheet.rest[:]=observer.sheet.rest
    assert not fresh.sheet.active.any()
    return fresh


def strength(v):
    return float(np.linalg.norm(v))


def experiment(board,event,later):
    cue={k:event[k] for k in ("history","action")}
    original=[]
    histories={}
    for arm in "ABC":
        brain=Recollection(board)
        incoming=brain.experience(event)
        if arm=="B":
            for _ in range(3):brain.recall(cue)
        if arm=="C":
            for _ in range(3):brain.experience(event)
        original.append(brain.source.tissue.rest.copy())
        immediate=transplant(board,brain.observer).inspect(cue)
        for e in later:brain.experience(e)
        fresh=transplant(board,brain.observer)
        views=fresh.inspect(cue)
        np.testing.assert_array_equal(fresh.inspect(cue,-1),views[::-1])
        histories[arm]=dict(immediate=immediate.tolist(),delayed=views.tolist())
        if arm=="B":
            # Reverse both the physical seam and its readback.
            fresh.sheet.rest[1]*=-1
            np.testing.assert_array_equal(fresh.inspect(cue,-1),views)
    np.testing.assert_array_equal(original[0],original[1])
    restored=[]
    for state in original:
        plain=Echo(board)
        plain.tissue.rest[:]=state
        restored.append(plain.read(cue))
    # Identical vector and dosing. Only the orientation of the last three loads varies.
    matched=[]
    for normals in ([1,-1,-1,-1],[1,1,1,1]):
        sheet=Observer(board)
        for normal in normals:sheet.receive(cue,incoming,normal)
        matched.append(transplant(board,sheet).inspect(cue))
    # With a straight join and identical inputs, both histories are the same.
    straight=Observer(board)
    for _ in range(4):straight.receive(cue,incoming,1)
    np.testing.assert_array_equal(straight.inspect(cue),matched[1])
    return dict(t=event["t"],parent=restored,ac_distance=strength(original[0]-original[2]),
                arms=histories,matched=np.array(matched).tolist())


def paired(board,a,b,later):
    # Both copies see both events in the same order. Only retrieval changes.
    matrix=[]
    source=[]
    for chosen in (a,b):
        brain=Recollection(board)
        for e in (a,b):brain.experience(e)
        cue={k:chosen[k] for k in ("history","action")}
        content=brain.source.read(cue)
        for _ in range(3):brain.recall(cue)
        for e in later:brain.experience(e)
        source.append(brain.source.tissue.rest.copy())
        fresh=transplant(board,brain.observer)
        actual,recalled=np.array([fresh.inspect(e) for e in (a,b)]).transpose(1,0,2)
        matrix.append(dict(experience=actual.tolist(),recall=recalled.tolist(),content=content))
    np.testing.assert_array_equal(*source)
    np.testing.assert_allclose(matrix[0]["experience"],matrix[1]["experience"],rtol=0,atol=1e-16)
    return matrix


def summarize(rows,pairs):
    def score(v):
        return strength(v[1])-strength(v[0])>1e-12
    results={}
    for stage in ("immediate","delayed"):
        results[stage]={arm:sum(score(r["arms"][arm][stage]) for r in rows) for arm in "ABC"}
    results["matched"]=[sum(score(r["matched"][j]) for r in rows) for j in (0,1)]
    results["parent_AC"]=sum(r["ac_distance"]>1e-12 for r in rows)
    results["parent_AB"]=sum(r["parent"][0]!=r["parent"][1] for r in rows)
    results["paired"]=sum(all(strength(m[i]["recall"][i])>strength(m[i]["recall"][1-i])+1e-12
                              for i in (0,1)) for m in pairs)
    results["n"]=len(rows)
    results["pairs"]=len(pairs)
    return results


def run(folder,verify=False):
    card=recollection.write(json.loads((PARENT/"genome.json").read_bytes()))
    board=recollection.grow(card)
    def check(file,value):
        if verify:
            if value!=json.loads((folder/file).read_bytes()):raise ValueError(file)
        else:save(folder/file,value)
    check("request.json",dict(operation="pandora/recollection.py",request=GOAL,
          context="A once, B once plus three recalls, C four exposures",body="fixed T1 replay"))
    check("genome.json",card)
    check("board.json",board)
    rows=[]
    pairs=[]
    for seed in SEEDS:
        with gzip.open(PARENT/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        trials=[experiment(board,e,events[i+1:i+4]) for i,e in enumerate(events[:-3])]
        matches=[paired(board,events[i],events[i+1],events[i+2:i+5]) for i in range(len(events)-4)]
        check(f"{seed}.json",dict(trials=trials,matches=matches))
        rows.extend(trials)
        pairs.extend(matches)
    results=summarize(rows,pairs)
    check("results.json",results)
    return dict(replayed=verify,results=results)


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
