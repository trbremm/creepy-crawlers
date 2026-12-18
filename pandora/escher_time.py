"""Escher sees timed ink through a one-bit shutter. python -m pandora.escher_time DIR"""
import json
import random
import subprocess
import sys
from itertools import combinations, product
from pathlib import Path
from .escher_wings import escher, session, ROOT, SEEDS, WORKER, node_env, cajal, save

ORDERS=list(product(range(2),repeat=3))
SHAPES=list(product((2,3,5),repeat=3))
MODES={"future":{},"one":{"greedy":True},"nearest":{"greedy":True,"near":True},
       "local":{"local":True},"tip":{"tip":True},"blind":{"hidden":True},
       "blindOne":{"hidden":True,"greedy":True},"cut":{"mute":True},
       "rule":{"rule":True},"blindRule":{"hidden":True,"rule":True}}


def teach(seed,board):
    rng=random.Random(seed)
    pairs=list(product(range(1,9),repeat=2))
    probes=[[int(i<a) for i in range(8)]+[int(i<b) for i in range(8)]+[0]*9 for a,b in pairs]
    labels=[int(a<b) for a,b in pairs]
    lessons=[(probes[i],labels[i]) for _ in range(55) for i in rng.sample(range(64),64)]
    r,=session(board,[dict(lessons=lessons,probes=probes)])
    print(seed,"comparisons",sum(a==b for a,b in zip(labels,r["tests"])),flush=True)
    return r["state"]


def trace(shape,bits):
    # Independent reference, concatenate each directed edge list.
    def arc(i,b):
        x=i*10
        h=shape[i] if b else -1
        ramp=list(range(1,h+1)) if b else [-1]
        return ([(x,0)]+[(x+1,y) for y in ramp]+[(x+k,h) for k in range(2,9)]
                +[(x+9,y) for y in ramp[::-1]]+[(x+10,0)])
    out=[(0,0)]
    for i in range(3):
        out.extend(arc(i,bits[i])[1:])
    for i in reversed(range(3)):
        out.extend(arc(i,1-bits[i])[::-1][1:])
    return list(map(list,out))


def films(shape):
    paths=[trace(shape,b) for b in ORDERS]
    assert len({frozenset(map(tuple,p)) for p in paths})==1
    return [[[int([x,0] in path[:t+1]) for t in range(len(path))] for x in (10,20,30)]
            for path in paths]


def fixed(data,start):
    columns=set(zip(*[sum(f[start:],[]) for f in data]))
    return max(sum(v.count(row)==1 for row in v) for qs in combinations(columns,3)
               for v in [list(zip(*qs))])


def worker(board,memory,rank,jobs):
    files=["pandora/escher_time.mjs","pandora/escher_wings.mjs","volumes/escher.mjs","volumes/voice.mjs"]
    script=WORKER.replace("pandora/cajal_school.mjs",files[0]).replace("board, specimenMesh","board, memory, rank")
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],"--input-type=module","-e",script]
    reply=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,memory=memory,rank=rank,jobs=jobs)).encode()))
    assert not reply["attempts"]
    return reply["results"]


def trial(seed,out):
    info=json.loads((ROOT/f"escher/wings/{seed}-memory.json").read_bytes())
    board=escher.grow(info["gene"])
    escher.say_back(board)
    memory={k:info["memory"][k] for k in ("axis","mark")}
    rank=save(out/f"{seed}-rank.json",teach(seed,board))
    scores={k:0 for k in [*MODES,"fixed","fixedBlind","flat","fast"]}
    cases=[]
    jobs=[]
    for shape in SHAPES:
        f=films(shape)
        for k,start in [("fixed",0),("fixedBlind",1)]:
            scores[k]+=fixed(f,start)
        for label,cut in list(MODES.items())+[("flat",{}),("fast",{})]:
            data=f
            if label=="flat":
                data=[[[1]*len(r) for r in movie] for movie in f]
            if label=="fast":
                data=[[[r[min(len(r)-1,t+2)] for t in range(len(r))] for r in movie] for movie in f]
            jobs.append(dict(shape=shape,cut=cut,films=data))
    results=worker(board,memory,rank,jobs)
    assert worker(board,memory,rank,jobs[:2])==results[:2]
    it=iter(results)
    for shape in SHAPES:
        records={}
        for label in [*MODES,"flat","fast"]:
            runs=next(it)
            scores[label]+=sum(x["path"]==trace(shape,b) for x,b in zip(runs,ORDERS,strict=True))
            records[label]=[{k:v for k,v in x.items() if k!="path"} for x in runs]
        cases.append(dict(shape=shape,records=records))
    save(out/f"{seed}-cases.json",cases)
    print(seed,scores,flush=True)
    return scores


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    save(out/"scores.json",{s:trial(s,out) for s in SEEDS})
