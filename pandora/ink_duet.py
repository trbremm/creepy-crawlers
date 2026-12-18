"""Equal-area duet. python -m pandora.ink_duet OUT [pilot]"""
import base64
import json
from pathlib import Path
import subprocess
import sys
import zlib
import numpy as np
from davinci.wing_graph import decompose
from .artist_pair import ROOT, WORKER, SEEDS, mendel, cajal, node_env, save

MODES=("soloD","soloE","neither","DtoE","EtoD","shift","both")


def play(seed,shape,modes,revision=1,settings=None):
    rows=json.loads((ROOT/"escher/wings/specimens.json").read_bytes())[shape.removesuffix("-T")]
    if shape.endswith("-T"):
        rows=["".join(row) for row in zip(*rows)]
    graph=decompose(rows)
    saved=json.loads((ROOT/f"escher/duet/{seed}-contacts.json").read_bytes())
    board=mendel.grow(mendel.write(seed))
    jobs=[dict(saved=saved,graph=graph,mode=mode,seed=seed,revision=revision,**(settings or {}).get(mode,{})) for mode in modes]
    if revision>=13:
        routing=mendel.grow(mendel.write(seed,routing=True))
        for job in jobs:
            job["routing"]=routing
    files=["pandora/ink_duet.mjs","davinci/paper_graph.mjs","volumes/artist_pair.mjs","volumes/voice.mjs","pandora/wing_inquiry.mjs","escher/territory.mjs"]
    script=WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],
         "--input-type=module","-e",script]
    reply=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not reply["attempts"]
    return dict(zip(modes,reply["results"],strict=True))


def unpack(s,w,h):
    return np.frombuffer(zlib.decompress(base64.b64decode(s)),dtype=np.uint8).reshape(h,w)


def spaces(mask,k):
    # Independent row-run component count. A dark third of a print pixel
    # suffices to carry a line. Ignore holes smaller than 12 print pixels.
    h,w=(a//k for a in mask.shape)
    light=mask[:h*k,:w*k].reshape(h,k,w,k).sum(axis=(1,3))*3<k*k
    parent=[]
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    last=[]
    area=[]
    for y,row in enumerate(light):
        segments=[]
        for a,b in np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2):
            i=len(parent)
            parent.append(i)
            area.append(int(b-a) if a and b<w and y and y<h-1 else -10000000)
            segments.append((a,b,i))
            for l,r,j in last:
                if a<r and b>l:
                    parent[root(j)]=i
        last=segments
    sizes={}
    for i,n in enumerate(area):
        j=root(i)
        sizes[j]=sizes.get(j,0)+n
    return sum(int(v>=12) for v in sizes.values())


def score(trial):
    w,h=trial["w"],trial["h"]
    pins=unpack(trial["pins"],w,h)
    scores=[]
    for frame in trial["snap"]:
        ink=unpack(frame["ink"],w,h)
        assert ink.sum()==trial["budget"] and ink.max()==1
        scores.append(dict(t=frame["t"],missing=int(np.sum(pins*(1-ink))),
                           cells=[spaces(ink,k) for k in (2,3,4)]))
    return scores


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    pilot="pilot" in sys.argv
    future="future" in sys.argv
    relation="relation" in sys.argv or future
    tiles="tiles" in sys.argv or relation
    triad="triad" in sys.argv or tiles
    modes=("free","both","wrong","free4","both4","soloD","soloE") if triad else MODES
    if tiles:
        modes+=("last",)
    scores={}
    for shape in (["Comet"] if pilot else ["Comet","Reed"]):
        scores[shape]={}
        for seed in SEEDS[:1] if pilot else SEEDS:
            trials=play(seed,shape,modes,9 if future else 8 if relation else 7 if tiles else 6 if triad else 1 if pilot else 5 if "guard" in sys.argv else 4 if "even" in sys.argv else 3 if "fork" in sys.argv else 2)
            assert len({v["snap"][0]["ink"] for v in trials.values()})==1
            if seed==11 and shape=="Comet":
                save(out/"plates.json",trials)
            scores[shape][seed]={k:score(v) for k,v in trials.items()}
            print(shape,seed,trials["both"]["budget"],{k:(v[-1]["cells"],v[-1]["missing"])
                  for k,v in scores[shape][seed].items()},flush=True)
    save(out/"scores.json",scores)
