"""Frozen readers and a blank canvas. Run with python -m pandora.sketch."""
import json
import random
import subprocess
import numpy as np
from mendel import cajal,escher,sketch
from .artist_pair import ROOT,WORKER,SEEDS,node_env,save
from .pebble import stone,tones
from .escher_vision import session

HOME=ROOT/"escher/sketch"


def pictures(lamp=-.8):
    y,x=np.mgrid[:18,:24]
    x=x-11.5
    y=y-9
    rock=np.zeros(432)
    ids,s=stone()
    rock[ids]=1-tones(s@[lamp,-.6])*.2
    circle=(x*x+y*y<=49)*(.6+.25*x/7+.13*y/7)
    block=((abs(x)<8)&(abs(y)<7))*(.6+.2*np.sign(x))
    peak=((abs(x)<(y+8)*.72)&(y<7))*(.6+.22*np.sign(x))
    return [np.ravel(t).tolist() for t in (np.zeros(432),rock,circle,block,peak)]


def camera(img):
    a=np.array(img).reshape(18,24)
    return [float(a[np.ix_(np.arange(18)*5//18==y,np.arange(24)*5//24==x)].mean())
            for y in range(5) for x in range(5)]


def reader(seed):
    organ=escher.grow(escher.retina(seed))
    rng=random.Random(seed)
    deck=[]
    for imgset in [pictures(),pictures(.8)]:
        for i,img in enumerate(imgset):
            for gain in (.65,.85,1):
                deck.append([camera([v*gain for v in img]),i])
    lessons=[example for _ in range(100) for example in rng.sample(deck,len(deck))]
    result=session(organ,[dict(lessons=lessons)])[0]
    return dict(organ=organ,state=result["state"])


def run(board,jobs,*,outline=False,ink_eye=False,gaze=False):
    files=["pandora/sketch.mjs","volumes/sketch.mjs","volumes/escher.mjs","volumes/voice.mjs"]
    if outline:
        files.insert(0,"pandora/outline.mjs")
    if ink_eye:
        files[:0]=["pandora/ink_eye.mjs","volumes/ink_eye.mjs","volumes/cajal_stop.mjs"]
    if gaze:
        files[:0]=["pandora/gaze.mjs","volumes/gaze.mjs"]
    script=WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],"--input-type=module","-e",script]
    reply=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not reply["attempts"]
    return reply["results"]


if __name__=="__main__":
    HOME.mkdir(exist_ok=True,parents=True)
    eyes=[reader(seed) for seed in SEEDS]
    for j,seed in enumerate(SEEDS):
        gene=sketch.write(seed)
        board=sketch.grow(gene)
        pair=[eyes[j],eyes[(j+1)%3]]
        job=dict(goals=pictures(),eyes=pair)
        school=run(board,[dict(job,practice=True)])[0]
        saved=school["state"]
        exam=dict(job,saved=saved)
        test,reverse=run(board,[exam,dict(exam,goals=pictures(.8))])
        assert run(sketch.grow(gene),[exam])==[test]
        print(seed,test["plan"],[(len(x["log"])-1,x["log"][-1]["vote"],x["log"][-1]["other"]) for x in test["all"]],
              "reverse",reverse["exam"]["live"]["log"][-1]["vote"],
              "cuts",[a["log"][-1]["vote"] for a in test["exam"].values()],flush=True)
        save(HOME/f"{seed}.json",dict(gene=gene,readers=[x["state"] for x in pair],school=school,test=test,reverse=reverse))
    save(HOME/"references.json",pictures())
