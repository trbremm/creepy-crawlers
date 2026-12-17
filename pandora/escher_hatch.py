"""Local surface to pen decisions, with the teacher disconnected at exam time."""
import base64
import json
import random
import subprocess
from collections import Counter
from statistics import median

from playwright.sync_api import sync_playwright
from mendel import escher
from .escher_atelier import HOME, ROOT, KIT, DIR, anatomy, pen, perform, read, offline, dump

OUT = HOME / "hatch"
TEST = (11.5, 14.5, 17.5, 19.5)
PARTS = {"plate":19.5, "skull":18, "wing":11.5}


def tangent(curve, height):
    x,y,a,b,c,d = curve
    lo,hi = 0,1
    for _ in range(18):
        t = (lo+hi)/2
        if (1-t)**2*y+2*t*(1-t)*b+t*t*d < height:
            lo = t
        else:
            hi = t
    return ((1-t)*(a-x)+t*(c-a))/((1-t)*(b-y)+t*(d-b))


def observe(page,radius,tube,shift):
    passes = page.evaluate("o=>demonstrations(o)",dict(radius=radius,tube=tube))
    for k,curves in enumerate(passes):
        pitch = median(b[0]-a[0] for a,b in zip(curves,curves[1:]))
        yield 10+5*k,radius-9,round((pitch-2)*4)
        for i in range(12):
            y = i+shift
            height = radius*((y+.5)/6-1)
            slopes = [tangent(c,height) for c in curves if c[1]<=height]
            action = 0
            if len(slopes)*2>=len(curves):
                action = max(1,min(15,8+round(5*median(slopes))))
            yield 5*k,y,action


def report(rows,actions):
    pairs = list(zip(rows,actions,strict=True))
    directions = [(t,a) for (x,y,t),a in pairs if x<10]
    return dict(exact=sum(a==t for t,a in directions),
                active=sum(bool(a)==bool(t) for t,a in directions),
                sign=sum((a-8)*(t-8)>0 and a!=0 for t,a in directions if t),
                pitch_quarter=sum(abs(a-t)<=1 for (x,y,t),a in pairs if x>=10))


def paint(actions,line):
    return dict(line=line,bands=[dict(actions=actions[i+1:i+13],pitch=2+actions[i]/4)
                                 for i in (0,13)])


def teach(page,extra):
    # First two columns of sensors represent pass identity and local depth.
    train = [r for radius in range(9,21) for r in observe(page,radius,False,0)]
    test = [r for tube in (False,True) for radius in TEST for r in observe(page,radius,tube,.18)]
    constants = {x:Counter(t for col,_,t in train if col==x).most_common(1)[0][0]
                 for x in (0,5,10,15)}
    summary = dict(bands=192,active_targets=sum(x<10 and t!=0 for x,y,t in test),
                   pitches=16,constant=report(test,[constants[x] for x,y,t in test]),runs=[])
    queries = [[x,y] for x,y,t in test]
    flipped = [[x,11-y if x<10 else y] for x,y in queries]
    for radius in PARTS.values():
        for k in range(2):
            queries.append([10+5*k,radius-9])
            queries.extend([5*k,i] for i in range(12))
    fresh = [r for radius in (10.25,13.75,16.25,18.75)
             for r in observe(page,radius,True,-.21)]
    for seed in (11,29,47):
        board = escher.grow(escher.scenes(seed))
        rng = random.Random(seed)
        lessons = [r for _ in range(6) for r in rng.sample(train,len(train))]
        pitch = [r for r in train if r[0]>=10]
        lessons.extend(r for _ in range(extra) for r in rng.sample(pitch,len(pitch)))
        taught,naive = offline(board,[dict(lessons=lessons,exam=queries),dict(exam=queries)])
        saved = taught["state"]
        if seed==11:
            path = OUT/("pupil.json" if extra else "pilot-pupil.json")
            path.write_text(json.dumps(dict(gene=board["gene"],state=saved),
                                       separators=(",",":"))+"\n",encoding="utf8",newline="\n")
            pupil = read(path)
            board,saved = escher.grow(pupil["gene"]),pupil["state"]
        replay,reverse,cut = offline(board,[dict(saved=saved,exam=queries),
            dict(saved=saved,exam=flipped),
            dict(saved=saved,probe=dict(inputs=queries[:len(test)],cut=dict(muteMotor=True)))])
        assert replay["actions"]==taught["actions"] and saved==replay["state"]
        assert all(f["action"]==0 for f in cut["fields"])
        summary["runs"].append(dict(seed=seed,restart=True,muted_ink=0,
            trained=report(test,replay["actions"][:len(test)]),
            naive=report(test,naive["actions"][:len(test)]),
            inverted=report(test,reverse["actions"])))
        if seed==11:
            chosen = replay["actions"][len(test):]
            flip, = offline(board,[dict(saved=saved,exam=[
                [x,11-y if x<10 else y] for x,y in queries[len(test):len(test)+26]])])
            inverted = flip["actions"]
        check, = offline(board,[dict(saved=saved,exam=[r[:2] for r in fresh])])
        summary["runs"][-1]["fresh"] = report(fresh,check["actions"])
    return summary,chosen,inverted


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page()
        page.context.set_offline(True)
        for name in ("style/pyro","bodygen/grow","bodygen/davinci","bodygen/leonardo"):
            src = subprocess.check_output(["git","show",KIT+":docs/"+name+".js"],cwd=ROOT)
            page.add_script_tag(content=src.decode())
        for script in ("atelier.js","hatch.js"):
            page.add_script_tag(path=str(HOME/script))
        plans,dna = anatomy(page)
        strokes = pen(dna,{r[0] for r in plans[0]})
        line, = perform(read(DIR/"11.json"),[dict(cue=0)])
        import sys
        pilot = "--pilot" in sys.argv
        summary,chosen,inverted = teach(page,0 if pilot else 18)
        paints = {name:paint(chosen[i*26:(i+1)*26],line) for i,name in enumerate(PARTS)}
        if not pilot:
            stages = page.evaluate("o=>stages(o)",dict(stroke=strokes["plate"][0],
                                   paint=paints["plate"],inverted=paint(inverted,line)))
            (OUT/"stages.png").write_bytes(base64.b64decode(stages.split(",")[1]))
        summary["readout"] = {name:p["bands"] for name,p in paints.items()}
        summary["ink"] = {name:page.evaluate("o=>witness(o)",dict(stroke=strokes[name][0],paint=p))
                          for name,p in paints.items()}
        output = page.evaluate("o=>compare(o)",dict(mode="pen",plans=plans,paints=paints,strokes=strokes))
        if not pilot:
            (OUT/"study.png").write_bytes(base64.b64decode(output["png"].split(",")[1]))
        assert all(m["overlap"]>0 for m in summary["ink"].values())
        print(summary)
        summary["visibility"] = output["checks"]
        if pilot:
            for run in summary["runs"]:
                del run["fresh"]
            assert read(OUT/"pilot.json")==summary
        else:
            dump(OUT/"checks.json",summary)
        browser.close()


if __name__=="__main__":
    main()
