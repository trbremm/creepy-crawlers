"""Narrow mark school. Nothing here assigns an object name or a position to a mark."""
import argparse
import json
import math
from pathlib import Path
import random

from mendel import escher
from .escher_vision import session
from .escher_school import dump
from . import escher_tree as tree

SEEDS=(11,29,47)
KINDS=("thread","gap","step","offset","plain")
XY=[(x,y) for y in range(-2,3) for x in range(-2,3)]


def samples(seed,n,fresh=False,paired=False,texture=False):
    rng=random.Random(seed)
    for i in range(n):
        kind=(("thread","step","thread","offset") if paired else KINDS)[i%(4 if paired else 5)]
        direction=rng.randrange(4)
        sign=rng.choice((-1,1))
        tilt=rng.uniform(.13,.25) if fresh else rng.uniform(0,.1)
        angle=direction*math.pi/4+tilt*rng.choice((-1,1))
        normal=math.sin(angle),-math.cos(angle)
        width=rng.choice((.32,.82)) if fresh else rng.uniform(.4,.72)
        off=rng.uniform(-.31,.31)
        if kind=="offset":
            off+=rng.choice((-1,1))*1.65
        base=rng.uniform(.12,.38)
        strength=rng.uniform(.32,.61)
        if texture:
            sx,sy=rng.uniform(-.05,.05),rng.uniform(-.05,.05)
            base=rng.uniform(.16,.42)
            strength=rng.uniform(.17,.48)
            off+=rng.uniform(-.26,.26)
            angle+=rng.uniform(-.19,.19)
            normal=math.sin(angle),-math.cos(angle)
        pixels=[]
        broken=[]
        for x,y in XY:
            d=x*normal[0]+y*normal[1]-off
            if texture and fresh:
                d+=.085*(x*normal[1]-y*normal[0])**2
            mark=math.exp(-.5*(d/width)**2)
            if kind=="gap" and abs(x*normal[1]-y*normal[0])<.9:
                mark=0
            if kind=="step":
                mark=float(d>0)
            if kind=="plain":
                mark=0
            noise=rng.uniform(-.035,.035)
            if texture:
                noise+=sx*x+sy*y+rng.uniform(-.038,.038)
            value=max(0,min(1,base+strength*mark+noise))
            if paired and kind=="thread":
                v=base+noise if abs(x*normal[1]-y*normal[0])<.9 else value
                v=max(0,min(1,v))
                broken.append(round(v if sign>0 else 1-v,5))
            pixels.append(round(value if sign>0 else 1-value,5))
        # One no-mark output, four dark and four light orientations.
        label=1+direction+4*(sign<0) if kind=="thread" else 0
        yield [pixels,label,kind]
        if broken:
            yield [broken,0,"gap"]


def score(test,actions):
    result={}
    for kind in KINDS:
        pairs=[(a,b) for (_,a,k),b in zip(test,actions,strict=True) if k==kind]
        if kind=="thread":
            result["detected"]=sum(b!=0 for a,b in pairs)
            result["directed"]=sum(b!=0 and (a-b)%4==0 for a,b in pairs)
            result["signed"]=sum(a==b for a,b in pairs)
        else:
            result[kind+"_false"]=sum(b!=0 for a,b in pairs)
    return result


def frozen(checkpoint,inputs,cut=None):
    board=escher.grow(checkpoint["gene"])
    result,=session(board,[dict(saved=checkpoint["state"],probes=inputs,cut=cut or {})])
    assert result["state"]==checkpoint["state"]
    return result["tests"]


def matched(data,actions):
    pairs=[(i,a) for i,(_,a,k) in enumerate(data) if k=="thread"]
    return dict(pairs=len(pairs),both=sum(actions[i]!=0 and (actions[i]-a)%4==0
                and actions[i+1]==0 for i,a in pairs),
                any_mark=sum(actions[i]!=0 for i,a in pairs),
                false_bridge=sum(actions[i+1]!=0 for i,a in pairs))


def exposure(pixels):
    lo,hi=min(pixels),max(pixels)
    return [round(.5+.88*(p-(lo+hi)/2)/max(.18,hi-lo),6) for p in pixels]


def train(out,paired=False,adapt=False,texture=False):
    out.mkdir(exist_ok=True,parents=True)
    test=list(samples(81739,1500,True))
    probes=[p for p,_,_ in test]
    old=json.loads((tree.HOME/"escher/drawings/separate.json").read_bytes())
    # The earlier output banks do not encode sign in the same way.
    prior=score(test,frozen(old,probes))
    del prior["signed"]
    report=dict(per_kind=300,prior=prior,runs=[])
    exam=list(samples(39411,800,True,True))
    questions=[p for p,_,_ in exam]
    report["prior_pairs"]=matched(exam,frozen(old,questions))
    if adapt:
        questions=list(map(exposure,questions))
        probes=list(map(exposure,probes))
    for seed in SEEDS:
        gene=escher.contrast(seed)
        board=escher.grow(gene)
        lessons=[[p,a] for p,a,_ in samples(1900+seed,5334 if paired else 8000,paired=paired,texture=texture)][:8000]
        if adapt:
            lessons=[[exposure(p),a] for p,a in lessons]
        rng=random.Random(seed)
        rng.shuffle(lessons)
        scrambled=list(zip([p for p,_ in lessons],rng.sample([a for _,a in lessons],len(lessons))))
        full,half,wrong,naive=session(board,[dict(lessons=lessons,probes=probes),
            dict(lessons=lessons[:4000]),dict(lessons=scrambled,probes=probes),dict(probes=probes)])
        resume,cut,mute,missing=session(board,[
            dict(saved=half["state"],lessons=lessons[4000:],probes=probes),
            dict(saved=full["state"],probes=probes,cut=dict(split=True)),
            dict(saved=full["state"],probes=probes,cut=dict(muteMotor=True)),
            dict(saved=full["state"],probes=[p[:12]+[.5]+p[13:] for p in probes])])
        assert resume["state"]==full["state"] and resume["tests"]==full["tests"]
        assert half["responses"]+resume["responses"]==full["responses"]
        path=out/f"eye-{seed}.json"
        dump(path,dict(gene=gene,state=full["state"],exposure=adapt))
        assert frozen(json.loads(path.read_bytes()),probes)==full["tests"]
        row=dict(seed=seed,restart=True)
        for key,run in [("trained",full),("naive",naive),("shuffled",wrong),
                        ("split",cut),("muted",mute),("centre_blind",missing)]:
            row[key]=score(test,run["tests"])
        row["paired_exam"]=matched(exam,frozen(json.loads(path.read_bytes()),questions))
        print(seed,row["trained"],row["paired_exam"],flush=True)
        report["runs"].append(row)
        dump(out/"eyes.json",report)


def observe(small,phase):
    pixels=list(zip(*[small[k::3] for k in range(3)]))
    visible=[i for i,(x,y) in enumerate(tree.GRID) if (x//4+3*(y//4))%5!=phase]
    hidden=sorted(set(range(len(pixels)))-set(visible))
    box=tree.pigments([pixels[i] for i in visible])
    # Never present a hidden site to the detector. Fill missing lens samples
    # with the central observation, even at the edge of a blank block.
    seen={i:tree.gray(pixels[i])[0] for i in visible}
    def lens(i):
        x,y=tree.GRID[i]
        return [round(1-(seen.get((y+v)*tree.W+x+u,seen[i])
                   if 0<=x+u<tree.W and 0<=y+v<tree.H else seen[i])/255,6) for u,v in XY]
    return visible,hidden,box,pixels,[lens(i) for i in visible]


def capture():
    with tree.sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge",args=["--disable-accelerated-2d-canvas"])
        small=tree.capture(browser.new_page(offline=True))[1]
        browser.close()
    return small


def narrow(luma):
    # Independent grading only. Count a ridge if both flanks two cells away
    # differ by 30 or more gray levels in the same direction.
    result={}
    for i,(x,y) in enumerate(tree.GRID):
        if not (2<=x<tree.W-2 and 2<=y<tree.H-2):
            continue
        for sign in (-1,1):
            if any(min(sign*(luma[i]-luma[i+d]),sign*(luma[i]-luma[i-d]))>=30
                   for d in (2,2*tree.W)):
                result[i]=sign
    return result


def measure(actions,box,pixels,hidden):
    luma=lambda row:[round(.299*r+.587*g+.114*b) for r,g,b in row]
    target=narrow(luma(pixels))
    marks=narrow(luma([box[a] for a in actions]))
    match={i for i in marks if marks[i]==target.get(i)}
    def error(indices):
        return round(sum(sum(abs(a-b) for a,b in zip(pixels[i],box[actions[i]]))
                         for i in indices)/(3*len(indices)),3)
    return dict(total=len(target),hits=len(match),false=len(marks)-len(match),
                hidden=sum(i in target for i in hidden),hidden_hits=len(match.intersection(hidden)),
                mark_error=error(target),hidden_error=error(hidden))


def jobs_for(seed,visible,labels,calls,code="spot"):
    keep=set(visible)
    spots=tree.sensors(code)
    rng=random.Random(seed)
    extra=random.Random(3100+seed)
    jobs=[]
    for tile in tree.TILES:
        ids=[j for j,i in enumerate(tile) if i in keep]
        passes=[rng.sample(ids,len(ids)) for _ in range(3)]
        rng.sample(ids,len(ids))  # preserve previous shuffle-control RNG use
        active=[j for j in ids if tile[j] in calls]
        for mode in ("prior","random","eye"):
            order=[]
            for row in passes:
                order.extend(row)
                if mode=="eye":
                    order.extend(j for j in row if j in active)
                if mode=="random":
                    order.extend(extra.sample(ids,len(active)))
            jobs.append(dict(lessons=[[spots[j],labels[tile[j]]] for j in order],probes=spots))
    return jobs


def save_memory(path,saved):
    # Keep one territory per line for inspection and checkpoint comparisons.
    head=json.dumps({k:v for k,v in saved.items() if k!="states"},allow_nan=False)
    rows=",\n".join(json.dumps(s,allow_nan=False,separators=(",",":")) for s in saved["states"])
    path.write_text(head[:-1]+', "states":[\n'+rows+'\n]}\n',"utf8",newline="\n")


def transfer(out,phase,small,variant="exposure"):
    visible,hidden,box,pixels,inputs=observe(small,phase)
    labels=[tree.closest(p,box) for p in pixels]
    nearest=labels.copy()
    for i in hidden:
        x,y=tree.GRID[i]
        j=min(visible,key=lambda k:(tree.GRID[k][0]-x)**2+(tree.GRID[k][1]-y)**2)
        nearest[i]=labels[j]
    grade=lambda a:measure(a,box,pixels,hidden)
    report=dict(phase=phase,visible=len(visible),nearest=grade(nearest),runs=[])
    for seed in SEEDS:
        row=dict(seed=seed)
        code="spot-half" if variant=="half" else "spot"
        tags={"exposure":("paired","exposure"),"textured":("textured",),"half":("exposure",)}
        for tag in tags[variant]:
            eye=json.loads((out/tag/f"eye-{seed}.json").read_bytes())
            assert eye["exposure"]==(tag!="paired")
            chosen=frozen(eye,list(map(exposure,inputs)) if eye["exposure"] else inputs)
            calls={i for i,a in zip(visible,chosen,strict=True) if a}
            row[tag+"_calls"]=len(calls)
        dest=out if variant=="exposure" else out/variant
        dest.mkdir(exist_ok=True)
        gene=escher.contrast(seed)
        jobs=jobs_for(seed,visible,labels,calls,code)
        results=session(escher.grow(gene),jobs)
        for j,key in enumerate(("prior","random","eye")):
            group=results[j::3]
            actions=tree.assemble([r["tests"] for r in group])
            row[key]=grade(actions)
            if key=="eye":
                saved=dict(code=code,gene=gene,box=box,states=[r["state"] for r in group])
                if seed==11 and phase==1:
                    save_memory(dest/"memory.json",saved)
                    saved=json.loads((dest/"memory.json").read_bytes())
                assert tree.replay_tiles(saved)==actions
            if seed==11 and phase==1:
                if key=="prior" and code=="spot":
                    assert actions==tree.replay_tiles(json.loads((tree.LAB/"spot.json").read_bytes()))
                tree.print_actions(dest/(key+".png"),actions,box)
        report["runs"].append(row)
        dump(dest/f"mask-{phase}.json",report)
        print(phase,seed,row[tag+"_calls"],[(row[k]["hits"],row[k]["false"])
              for k in ("prior","random","eye")],flush=True)


def curved(out):
    exam=list(samples(90481,800,True,True,True))
    rows={}
    for variant in (".","paired","exposure","textured"):
        rows[variant]=[]
        for seed in SEEDS:
            saved=json.loads((out/variant/f"eye-{seed}.json").read_bytes())
            inputs=[exposure(p) if saved["exposure"] else p for p,a,k in exam]
            rows[variant].append(matched(exam,frozen(saved,inputs)))
    dump(out/"curved.json",rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--frozen",action="store_true",help="reuse eyes in the output directory")
    args=parser.parse_args()
    if not args.frozen:
        train(args.out)
        train(args.out/"paired",True)
        train(args.out/"exposure",True,True)
        train(args.out/"textured",True,True,True)
    curved(args.out)
    small=capture()
    for phase in (1,3):
        transfer(args.out,phase,small)
        transfer(args.out,phase,small,"textured")
        transfer(args.out,phase,small,"half")


if __name__=="__main__":
    main()
