"""Teach local motion on blank paper and test the frozen mark organ."""
import json
import math
import argparse
from pathlib import Path
import random
import subprocess
from mendel import cajal, drawing
from .cajal_school import ROOT, WORKER, SEEDS
from .escher_school import dump, node_env

FILES=["pandora/escher_marks.mjs","volumes/escher_marks.mjs","volumes/voice.mjs"]
DIR=ROOT/"escher"/"dna"
GOAL=["Let's teach primitives, not tracing. Then we can have a drawing dna",
      "The computer vision lessons from this will be about how forms and shapes relate. Turtles all the way",
      "That was just a reference to how this project builds things recursively"]


def session(gene,jobs):
    board=drawing.grow(gene)
    cmd=["node","--permission",*["--allow-fs-read="+f for f in FILES],
         "--input-type=module","-e",WORKER.replace("pandora/cajal_school.mjs",FILES[0])]
    data=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    if data["attempts"] or len(jobs)!=len(data["results"]):
        raise ValueError("Offline session failed")
    for job,result in zip(jobs,data["results"]):
        if "saved" in job and "lessons" not in job and result["state"]!=job["saved"]:
            raise ValueError("Exam changed the pupil")
    return data["results"]


def teacher(cue,size,n=32):
    # Only the school and independent evaluator see ideal geometry.
    for i in range(n+1):
        t=i/n
        a=2*math.pi*t
        x,y=((t,0),(t,-4*t*(1-t)),((1-math.cos(a))/2,-math.sin(a)/2),(t,math.sin(a)))[cue]
        yield [size*x,size*y]


def lessons(gene):
    rows=[]
    for size in (.5,1,1.5):
        for cue in range(4):
            path=list(teacher(cue,size,gene["duration"]))
            prior=[0,0]
            for i,(p,q) in enumerate(zip(path,path[1:])):
                speed=[(b-a)*gene["gear"] for a,b in zip(p,q)]
                rows.append([cue,size,p+prior,i==0,speed])
                prior=speed
    random.Random(gene["seed"]).shuffle(rows)
    return rows


def errors(requests,marks):
    def rms(cue,size,stroke):
        distances=[math.dist(a,b)/size for a,b in zip(teacher(cue,size),stroke,strict=True)]
        return math.sqrt(sum(d*d for d in distances)/len(distances))
    return {name:round(max(rms(c,s,m) for (c,s),m in zip(requests,marks,strict=True) if c==k),7)
            for k,name in enumerate(drawing.MARKS)}


def school(seed,out):
    gene=drawing.write(seed)
    trials=lessons(gene)
    requests=[[c,s] for c in range(4) for s in (.33,.83,1.25,1.8)]
    job=dict(lessons=trials,requests=requests)
    whole,half,frozen=session(gene,[job,dict(lessons=trials[:192]),dict(job,freeze=True)])
    file=out/f"{seed}.json"
    dump(file,dict(gene=gene,state=whole["state"]))
    saved=json.loads(file.read_bytes())
    jobs=[dict(saved=saved["state"],requests=requests,cut=cut) for cut in
          ({},{"blind":True},{"split":True},{"mute":True})]
    resumed,*checks=session(saved["gene"],[dict(saved=half["state"],lessons=trials[192:],requests=requests),*jobs])
    assert resumed["state"]==whole["state"] and half["responses"]+resumed["responses"]==whole["responses"]
    assert resumed["marks"]==whole["marks"]==checks[0]["marks"]
    return dict(seed=seed,restart=True,**{name:errors(requests,r["marks"]) for name,r in
                zip(("learned","feedback_removed","split","mute","frozen"),[*checks,frozen])})


def perform(pupil,commands,cut=None):
    # The only input to a stroke is cue and drive. Each call starts at rest.
    requests=[[c["cue"],1] for c in commands]
    result,=session(pupil["gene"],[dict(saved=pupil["state"],requests=requests,cut=cut or {})])
    return result["marks"]


def draw(card,pupil):
    from escher.marks import line
    commands=drawing.expand(card)
    marks=perform(pupil,commands)
    return [line(c,m) for c,m in zip(commands,marks,strict=True)]


def build(out):
    from copy import deepcopy
    from escher.marks import sheet,line
    out.mkdir(exist_ok=True,parents=True)
    stats=[school(seed,out) for seed in SEEDS]
    pupil=json.loads((out/"11.json").read_bytes())
    card=json.loads((DIR/"bestiary.json").read_bytes())
    original=draw(card,pupil)
    forms=card["forms"]
    counts=[len(drawing.expand(subtree(card,row[0]))) for row in forms["sheet"]]
    panels=[]
    start=0
    for i,(row,n) in enumerate(zip(forms["sheet"],counts,strict=True)):
        name=row[0]
        x,y=240*(i%2),120*(i//2)
        content=f'<g transform="translate({-x} {-y})">'+"".join(original[start:start+n])+"</g>"
        start+=n
        panels.append((6+x+6*(i%2),6+y+6*(i//2),240,120,name,content))
        (out/(name+".svg")).write_text(sheet([(0,0,240,120,name,content)],240,120),newline="\n")
    assert start==len(original)
    (out/"panel.svg").write_text(sheet(panels,498,258),newline="\n")
    edited=deepcopy(card)
    edited["forms"]["eye"][0][8]="ash"
    changed=draw(edited,pupil)
    affected=[i for i,(a,b) in enumerate(zip(original,changed,strict=True)) if a!=b]
    assert len(affected)==6
    commands=drawing.expand(card)
    assert all(commands[i]["form"]=="eye" for i in affected)
    variants=[]
    edits=[]
    for j,height in enumerate((.1,5,12)):
        version=deepcopy(card)
        version["forms"]["arm"][0][4]=height
        lines=original if height==5 else draw(version,pupil)
        diff=[i for i,(a,b) in enumerate(zip(original,lines,strict=True)) if a!=b]
        assert len(diff)==(0 if height==5 else 8)
        assert all(commands[i]["form"]=="arm" for i in diff)
        edits.append(dict(height=height,changed=diff))
        content='<g transform="translate(-293 -119)">'+''.join(lines[-counts[-1]:])+'</g>'
        variants.append((6+j*142,6,136,120,str(height),content))
    (out/"variation.svg").write_text(sheet(variants,432,132),newline="\n")
    simple=[dict(cue=k,matrix=[70,0,0,24,15+110*k,62],width=2,fill="air") for k in range(4)]
    demo=[]
    for i,cut in enumerate(({},dict(blind=True))):
        strokes=perform(pupil,simple,cut)
        demo.append((5,5+112*i,440,106,"feedback" if not i else "feedback removed",
                     "".join(line(c,m) for c,m in zip(simple,strokes))))
    (out/"practice.svg").write_text(sheet(demo,450,228),newline="\n")
    report=dict(goal=GOAL,stroke_count=start,arm_edits=edits,eye_edit=affected,counts=counts,runs=stats)
    dump(out/"report.json",report)
    return report


def subtree(card,root):
    forms={}
    def collect(name):
        if name in forms or name in drawing.MARKS:
            return
        forms[name]=card["forms"][name]
        for row in forms[name]:
            collect(row[0])
    collect(root)
    return dict(card,root=root,forms=forms)


if __name__=="__main__":
    from escher.marks import sheet
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=DIR,help="Checkpoint and evidence directory")
    parser.add_argument("--dna",type=Path,help="Render a drawing genome with the frozen pupil")
    parser.add_argument("--file",type=Path,default=Path("sketch.svg"))
    args=parser.parse_args()
    if args.dna:
        card=json.loads(args.dna.read_bytes())
        pupil=json.loads((args.out/"11.json").read_bytes())
        content="".join(draw(card,pupil))
        args.file.write_text(sheet([(0,0,480,240,"Drawing DNA",content)],480,240),encoding="utf8",newline="\n")
    else:
        print(build(args.out))
