"""Grow a drawing-v1 card from anatomy. Coordinates in local body units."""
from copy import deepcopy
import json
from pathlib import Path
from . import drawing

PAINT={"sage","honey","rust","paper","ash"}
LENGTH={"short","long","small","large"}
LIMITS=dict(body=1,segment=10,head=1,leg=20,wing=6,eye=6,antenna=4,fin=8,
            tail=1,arm=16,spot=12,horn=4)
PAIRS={"leg","fin","wing"}


def check(condition,message):
    if not condition:
        raise ValueError(message)


def anatomy(items):
    spec={}
    for item in items:
        part,n,traits,mount=(item[k] for k in ("part","count","traits","mount"))
        check(part in LIMITS and part not in spec,f"Unknown or repeated part {part}")
        check(type(n) is int and 1<=n<=LIMITS[part],f"Use 1 to {LIMITS[part]} {part}(s)")
        groups={"body":[PAINT,{"round","oval","long"}],"head":[PAINT,{"small","large"}],
                "segment":[],"tail":[{"forked"},LENGTH],"spot":[PAINT]}.get(part,[LENGTH])
        check(len(set(traits))==len(traits) and all(t in set().union(*groups) for t in traits)
              and all(len(set(traits)&g)<=1 for g in groups),f"Unsupported modifiers for {part}: {traits}")
        check(mount is None or part in PAIRS,f"Cannot mount {part} on a segment")
        if part in PAIRS:
            check(n%2==0,f"Supply an even number of {part}s")
        spec[part]=dict(count=n,traits=traits,mount=mount)
    check("body" in spec,"Describe one body")
    segments=spec.get("segment",{}).get("count",1)
    for part,item in spec.items():
        m=item["mount"]
        if m is not None:
            check("segment" in spec and (m=="each" or type(m) is int and 1<=m<=segments),
                  "Mount must name an existing segment, numbered from the head")
            if m=="each":
                item["count"]*=segments
            check(item["count"]<=LIMITS[part],f"Too many {part}s after repetition")
    return spec


def compile_card(items):
    spec=anatomy(items)
    def count(k): return spec.get(k,{}).get("count",0)
    def traits(k): return spec.get(k,{}).get("traits",[])
    def paint(k,default): return next((t for t in traits(k) if t in PAINT),default)
    def scale(k):
        return next((v for a,v in [("long",1.35),("large",1.25),("small",.73),("short",.65)]
                     if a in traits(k)),1)
    # Copy only reusable subforms and their dependencies. No complete card.
    source=json.loads((Path(__file__).resolve().parents[1]/"escher/dna/bestiary.json").read_bytes())["forms"]
    forms={}
    def borrow(k):
        if k not in forms and k not in drawing.MARKS:
            forms[k]=deepcopy(source[k])
            for row in forms[k]: borrow(row[0])
    def loop(w,h,fill):
        return ["loop",-w/2,0,w,h,0,[1,0,0,0],1.8,fill]
    def make(k,rows):
        forms[k]=rows
        for row in rows: borrow(row[0])
    n=count("segment") or 1
    length=114 if "long" in traits("body") else 54 if "round" in traits("body") else 86
    length=max(length,13*n)
    height=54 if "round" in traits("body") else 34 if length>=110 else 42
    half=length/2
    pitch=length/n
    h=height/2
    face=half+(10*scale("head") if count("head") else -min(17,half*.48))
    mounts=[]
    layers=[[],[],[],[],[]]
    def add(part,form,x,y,sx=1,sy=1,angle=0,layer=0,segment=None):
        borrow(form)
        layers[layer].append([form,x,y,sx,sy,angle])
        mounts.append(dict(part=part,form=form,anchor=[x,y],segment=segment,layer=layer))
    if n==1:
        make("trunk",[loop(length,height,paint("body","honey")),
                      ["dust",-half*.50,h*.5,1,1,4],
                      ["bow",-half*.55,-h*.6,length*.43,h*.15,0]])
    else:
        borrow("plate")
        forms["plate"][0][8]=paint("body","honey")
    for j in range(n):
        taper=1-.30*abs((j+.5)/n*2-1)**2
        if n>1:
            add("segment","plate",half-(j+.5)*pitch,0,pitch/17,height*taper/39,layer=2,segment=j+1)
        else:
            add("body","trunk",0,0,layer=2,segment=1)
    for part in ("leg","fin","wing"):
        total=count(part)//2
        for i in range(total):
            mount=spec[part]["mount"]
            qty=total//n if mount=="each" else total
            index=i%qty
            u=(index+.5)/qty
            slot=i//qty+1 if mount=="each" else mount
            if slot is None:
                x=length*(.5-u)*.8
                if part=="wing": x=x*.6+half*.27
                slot=min(n,int((half-x)/pitch)+1)
            else:
                x=half-(slot-1+u)*pitch
            z=scale(part)
            for s in (-1,1):
                if part=="leg":
                    add(part,"limb",x,s*h*.57,z,s*z, s*((-22 if count("wing") else 10)+44*(u-.5)),layer=1,segment=slot)
                elif part=="fin":
                    add(part,"fin",x,s*h*.59,z,s*z,s*(100+53*u),segment=slot)
                else:
                    add(part,"wing",x,s*h*.44,z,-s*z,s*(104+65*u),0,slot)
    for i in range(count("arm")):
        a=360*i/count("arm")
        add("arm","arm",0,0,scale("arm")+max(0,half-26)/45,scale("arm"),a)
    if count("tail"):
        z=scale("tail")
        if "forked" in traits("tail"):
            make("fluke",[["fin",0,0,1,1,148],["fin",0,0,1,-1,212]])
        else:
            make("fluke",[["wave",0,0,-49,7,0,[1,0,0,0],4],["knot",-49,0,1,1,0]])
        add("tail","fluke",-half+4,0,z,z)
    if count("head"):
        z=scale("head")
        make("skull",[loop(34,36,paint("head","rust"))])
        add("head","skull",face,0,z,z,layer=3)
    for part in ("horn","antenna"):
        for i in range(count(part)):
            u=(i+.5)/count(part)-.5
            z=scale(part)
            add(part,"antenna" if part=="antenna" else "fin",face+6,u*26,
                z if part=="antenna" else z*.57, z if u<=0 else -z, u*110)
    for i in range(count("eye")):
        m=count("eye")
        y=((i%3)-1)*9 if m>3 else (i-(m-1)/2)*14
        z=min(1.12,2.25/m)*scale("eye")
        add("eye","eye",face+(4 if i<3 else -5),y,z,z,layer=4)
    if count("spot"):
        make("fleck",[loop(5,5,paint("spot","rust"))])
        for i in range(count("spot")):
            x=length*(-.38+.58*(i+.5)/count("spot"))
            add("spot","fleck",x,(-1)**i*h*.32,layer=3)
    if "eye" in forms:
        forms["eye"][1]=["loop",0,-1.7,2.4,2.4,0,[1,0,0,0],.2,"paper"]
    for j,layer in enumerate(layers):
        if layer:
            forms["layer"+str(j)]=layer
    forms["animal"]=[[k,0,0,1,1,0] for k in list(forms) if k.startswith("layer")]
    card=dict(format="drawing-v1",root="animal",forms=forms)
    drawing.expand(card)
    return card,dict(spec=spec,mounts=mounts)
