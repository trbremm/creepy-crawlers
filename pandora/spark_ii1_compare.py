"""Read-only, same-definition comparison of two local Yin windows."""
import math
import json
import statistics as st
import sys
from itertools import groupby
from pathlib import Path


def audit(w,limit=1e9):
    state=json.loads((w.parent/"checkpoint.json").read_bytes())["state"]
    m=state["inquiry"]
    rows=[]
    for f in map(json.loads,w.open(encoding="utf-8")):
        if f["event"]!="frame":continue
        if not rows:start=f["host_t"]
        t=f["host_t"]-start
        if t>limit:break
        q=f["intent"]["inquiry"]
        p=f["sample"]
        eye=q.get("eye",math.tanh((p["light"]-m["base"][0])/6))
        rows.append(dict(t=t,v=math.hypot(*p["velocity"]),motor=f["motor"],mode=f["mode"],
            xy=q["xy"],angle=f["angle"],sat=abs(eye)>.99,eye=eye,light=p["light"],
            hit=f["intent"]["thump"]["hit"],collision=sum(e["event"]=="collision_detected" for e in f["events"]),
            flag=q.get("external",0)>.5,shift=math.hypot(*q.get("shift",[0,0]))))
    r=[x for x in rows if x["mode"]=="open"]
    runs=[list(b) for k,b in groupby(r,key=lambda x:x["motor"]>0 and x["v"]<.004) if k]
    print("seconds frames open powered",rows[-1]["t"],len(rows),len(r),sum(x["motor"]>0 for x in r))
    print("motor mean peak speed median mean",st.mean(x["motor"] for x in r),max(x["motor"] for x in r),st.median(x["v"] for x in r),st.mean(x["v"] for x in r))
    print("slow frames, max span",sum(map(len,runs)),sorted([(b[-1]["t"]-b[0]["t"],b[0]["t"],len(b)) for b in runs],reverse=True)[:2])
    print("turns",sum(abs((y["angle"]-x["angle"]+180)%360-180)>90 for x,y in zip(r,r[1:])))
    print("collision,hit,sat,flag,shifts",*[sum(x[k] for x in rows) for k in ("collision","hit","sat","flag")],sum(x["shift"]>0 for x in rows))
    print("span",*[max(a)-min(a) for a in zip(*(x["xy"] for x in rows))],"end",rows[-1]["xy"])
    print("light med min max",st.median(x["light"] for x in rows),min(x["light"] for x in rows),max(x["light"] for x in rows))
    print("ticks rests",m["ticks"],state["adaptive"]["sheet"]["rests"])
    return rows

def compare(w):
    from mendel.spark_ii1 import grow,write
    g=grow(write())["delay"]
    def inputs(p):
        for name,scales in g["ports"]:
            values=[p.get("light")] if name=="light" else p["ports"].get(name)
            for j,u in enumerate(scales):
                yield (None if not values else values[j]),u,name
    prev=None
    n=old=new=hits=0
    centre=None
    scale=0
    error=[0.,0.]
    counts=[0]*32
    totals=[0.]*32
    hist=[[],[]]
    bank={}
    last={}
    scores=[]
    drift=[0.,0.]
    maxgap=0
    for f in map(json.loads,w.open(encoding="utf-8")):
        if f["event"]!="frame":continue
        p=f["sample"]
        q=f["intent"]["inquiry"]
        if not n:
            base=[p["light"],p["ports"]["accelerometer"][2]]
        n+=1
        log=math.log1p(p["light"])
        if centre is None:centre=log
        delta=log-centre
        light=math.tanh(delta/(.18+2*scale))
        centre+=.04*delta
        scale+=.04*(abs(delta)-scale)
        fixed=math.tanh((p["light"]-base[0])/6)
        old+=abs(fixed)>.99
        new+=abs(light)>.99
        assert abs(light-q.get("eye",light))<1e-8
        target=[q.get("eye",fixed),math.tanh((p["ports"]["accelerometer"][2]-base[1])/.2)]
        cell=tuple(math.floor(z/.016+.5) for z in q["xy"])
        slot=tuple(i%41 for i in cell)
        if bank.get(slot)==cell and f["host_t"]-last[cell]>=10:
            scores.append([(y-z)**2 for j,y in enumerate(target) for z in [q["prior"][j],st.mean(hist[j][-16:])]])
        bank[slot]=cell
        last[cell]=f["host_t"]
        for j,y in enumerate(target):hist[j].append(y)
        for j,dx in enumerate(q.get("shift",[0,0])):drift[j]+=dx
        if prev:
            maxgap=max(maxgap,f["host_t"]-prev["host_t"])
            for i,((u,unit,name),(v,_,_)) in enumerate(zip(inputs(prev["sample"]),inputs(p))):
                if u is None or v is None or name=="applied_roll":continue
                d=(v-u)/unit
                for k in (2*i,2*i+1):
                    y=min(1.,abs(d)) if abs(d)>g["threshold"] and (d<0)==(k%2) else 0.
                    if counts[k]:
                        error[0]+=(prev["intent"]["forecast"][k]-y)**2
                        error[1]+=(totals[k]/counts[k]-y)**2
                        hits+=1
                    counts[k]+=1
                    totals[k]+=y
        prev=f
    print("both encoders",n,old,new,"signed correction",drift,"largest gap",maxgap)
    print("forecast, mean",hits,[x/hits for x in error])
    print("delayed returns",len(scores),"light, recent, z, recent",list(map(st.mean,zip(*scores))))


if __name__=="__main__":
    first,second=map(Path,sys.argv[1:])
    a=audit(first)
    audit(second)
    audit(second,a[-1]["t"])
    for path in (first,second):
        compare(path)
