"""Pandora's visual stroke bench. Python standard library and local Node."""
import argparse
import json
import math
from pathlib import Path
import random
import subprocess

from mendel import cajal, escher
from .cajal_school import ROOT, WORKER, SEEDS, digest
from .escher_school import dump, node_env

GOAL = "Let's teach Escher to draw the creatures himself from elementary strokes, without the stamps. (it's also a research in computer vision with our method)"
FILES = ["pandora/escher_vision.mjs","volumes/escher.mjs","volumes/voice.mjs"]
DIR = ROOT/"escher"
HEADER = b"P5\n240 120\n255\n"


def camera(path):
    raw = path.read_bytes()
    if not raw.startswith(HEADER) or len(raw)!=len(HEADER)+28800:
        raise ValueError("Expected 240 by 120 P5 camera frame")
    return list(raw[len(HEADER):])


def session(board,jobs):
    if escher.say_back(board)["format"] not in ("escher-retina-v1","escher-contrast-v1","escher-reader-v1","escher-extension-v1"):
        raise ValueError("Wrong pupil")
    script = WORKER.replace("pandora/cajal_school.mjs", FILES[0])
    cmd = ["node","--permission",*["--allow-fs-read="+f for f in FILES],
           "--input-type=module","-e",script]
    out = json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    if out["attempts"] or len(out["results"])!=len(jobs):
        raise ValueError("Offline session failed")
    return out["results"]


def bars(seed,n,exam=False,edge=False,reverse=False):
    rng = random.Random(seed)
    for i in range(n):
        k = rng.randrange(4)
        angle = k*math.pi/4 + (rng.choice([-1,1])*rng.uniform(.13,.25) if exam else rng.uniform(-.09,.09))
        strength = rng.uniform(.38,.95)
        base = rng.uniform(0,.13)
        width = rng.uniform(.38,.85)
        offset = rng.uniform(-.78,.78)
        answer = k+1
        if i%3==1:
            answer = 0
            offset = rng.choice([-1,1])*rng.uniform(1.45,3.8)
        if i%7==3:
            answer = 0
            strength = 0
            base = rng.random()*.8
        pixels = []
        for y in range(-2,3):
            for x in range(-2,3):
                d = x*math.sin(angle)-y*math.cos(angle)-offset
                mark = float((d>0)!=reverse) if edge else math.exp(-.5*(d/width)**2)
                v = base+strength*mark+rng.uniform(-.02,.02)
                pixels.append(round(max(0,min(1,v)),4))
        yield pixels,answer


def practice(seed):
    board=escher.grow(escher.retina(seed))
    lessons=list(bars(seed,4800))
    exam=list(bars(801,600,True))
    probes=[p for p,a in exam]
    job=dict(lessons=lessons, probes=probes)
    trained,frozen,half=session(board,[job,dict(job,freeze=True),dict(lessons=lessons[:2400])])
    resumed,cut,silent=session(board,[dict(saved=half["state"],lessons=lessons[2400:],probes=probes),
        dict(saved=trained["state"],probes=probes,cut=dict(split=True)),
        dict(saved=trained["state"],probes=probes,cut=dict(muteMotor=True))])
    assert resumed["state"]==trained["state"] and resumed["tests"]==trained["tests"]
    assert trained["responses"]==half["responses"]+resumed["responses"]
    def correct(pred):
        return sum(a==b for (_,a),b in zip(exam,pred,strict=True))
    return board,trained,frozen,dict(seed=seed,trained=correct(trained["tests"]),
        constant=max(correct([k]*len(exam)) for k in range(5)),frozen=correct(frozen["tests"]),
        split=correct(cut["tests"]),mute=correct(silent["tests"]),restart=True,
        sample=dict(pixels=probes[0],expected=exam[0][1],response=trained["trace"]))

def intervention(frames,drawings):
    a,b=frames[-3:-1]
    aa,bb=drawings[-3:-1]
    pixels={i for i,(v,w) in enumerate(zip(a,b)) if v!=w}
    def touches(x,y):
        return any(240*j+i in pixels for j in range(max(y-2,0),min(y+3,120))
                   for i in range(max(x-2,0),min(x+3,240)))
    from escher.strokes import positions
    changes=[p for p,u,v in zip(positions(),aa,bb) if u!=v]
    return dict(changed_pixels=len(pixels),changed_commands=len(changes),
                outside=sum(not touches(*p) for p in changes))


def transfer(board,trained,frames,out,seed):
    from escher.strokes import svg,plate,mask,silhouette,boundary,dice
    solids=[silhouette(f) for f in frames]
    # Equal continued practice. One half of the mixed arm uses half-planes.
    old=list(bars(seed+500,2400))
    more=list(bars(seed+700,2400))
    edges=list(bars(seed+700,2400,edge=True))
    exam=list(bars(801,600,True))+list(bars(802,600,True,edge=True))
    common=dict(saved=trained["state"],probes=[p for p,a in exam])
    def weave(other):
        return [t for pair in zip(old,other) for t in pair]
    base,extra,mixed=session(board,[dict(common,frames=solids),
        dict(common,lessons=weave(more),frames=solids),
        dict(common,lessons=weave(edges),frames=solids)])
    def results(r):
        got=[p==a for p,(_,a) in zip(r["tests"],exam,strict=True)]
        return dict(bars=sum(got[:600]),steps=sum(got[600:]),
                    rim=[dice(boundary(f),mask(d)) for f,d in zip(solids,r["drawings"],strict=True)])
    if seed==11:
        dump(out/"mixed.json",dict(gene=board["gene"],state=mixed["state"]))
        for i,name in enumerate(["fish","pillbug"]):
            (out/(name+"-rim.svg")).write_text(svg(240,120,plate(mixed["drawings"][i])),newline="\n")
    return dict(base=results(base),extra=results(extra),mixed=results(mixed))


def build(out):
    from escher.strokes import measure, print_set
    out.mkdir(exist_ok=True,parents=True)
    paths=sorted((DIR/"retinas").glob("*.pgm"))
    names=[p.stem for p in paths]
    assert names==[f"{a}{i}" for a in ("fish","pillbug") for i in range(3)]
    frames=list(map(camera,paths))
    report=dict(goal=GOAL,frames=digest(frames),runs=[])
    for seed in SEEDS:
        board,trained,frozen,row=practice(seed)
        file=out/f"{seed}.json"
        dump(file,dict(gene=escher.say_back(board),state=trained["state"]))
        saved=json.loads(file.read_bytes())
        exam=dict(saved=saved["state"],frames=frames)
        live,control,blank,split=session(escher.grow(saved["gene"]),[
            exam,dict(exam,saved=frozen["state"]),dict(exam,frames=[[255]*28800]),
            dict(exam,frames=frames[:1],cut=dict(split=True))])
        assert live["state"]==trained["state"]
        drawings=live["drawings"]
        row.update(white_ink=sum(map(bool,blank["drawings"][0])),
                   split_ink=sum(map(bool,split["drawings"][0])),
                   intervention=intervention(frames,drawings),
                   images={name:measure(frame,acts,base) for name,frame,acts,base in
                           zip(names,frames,drawings,control["drawings"],strict=True)})
        row["transfer"]=transfer(board,trained,[frames[1],frames[3]],out,seed)
        report["runs"].append(row)
        print(seed,row["trained"],row["intervention"],row["transfer"],flush=True)
        if seed==SEEDS[0]:
            print_set(out,names,drawings)
            (out/"motors.json").write_text(json.dumps(dict(zip(names,drawings)),separators=(",",":"))+"\n",newline="\n")
    dump(out/"report.json",report)
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=DIR/"drawings")
    parser.add_argument("--camera",type=Path,help="Draw one binary PGM (P5, 240x120, 255)")
    parser.add_argument("--file",type=Path,default=Path("sketch.svg"))
    parser.add_argument("--pupil",choices=["11","29","47","mixed","shared","separate"],default="11")
    args=parser.parse_args()
    if args.camera:
        from escher.strokes import svg,plate
        from escher.strokes import pen
        saved=json.loads((args.out/(args.pupil+".json")).read_bytes())
        result,=session(escher.grow(saved["gene"]),[dict(saved=saved["state"],frames=[camera(args.camera)])])
        args.file.write_text(svg(240,120,plate(list(map(pen,result["drawings"][0])))),newline="\n")
    else:
        build(args.out)
