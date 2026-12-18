"""Paired interventions on interrupted, isolated contact memory."""
import itertools
import json
from pathlib import Path
import random
import subprocess

from .seam_school import ROOT, session, train, score, dna, partition, cases

LAB=ROOT/"ouroboros/contact-memory"
MODULES=["pandora/contact_lab.mjs","volumes/return_seams.mjs","volumes/voice.mjs"]
SEEDS=(11,29,47,101,103,107)


def call(gene, op, items, links=None):
    cmd=["node","--permission",*["--allow-fs-read="+f for f in MODULES],MODULES[0]]
    packet=dict(board=dna.grow(gene),op=op,items=items,links=links)
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,
                       input=json.dumps(packet,allow_nan=False).encode(),timeout=180))


def noops(seed):
    rng=random.Random(seed+8100)
    choices=[rng.sample(range(4),2) for _ in range(4)]
    train_rows,exam=[],[]
    for row in cases(2):
        a,b=row["edits"]
        held=(b in choices[row["start"]] and a%2==row["answers"][1][a//2])
        (exam if held else train_rows).append(row)
    assert (len(train_rows),len(exam))==(48,16)
    return train_rows,exam


def codes(gene,rows,seed):
    rng=random.Random(seed)
    return call(gene,"encode",[dict(symbols=row["observations"],gaps=[
        rng.randrange(32) if seed else 0 for _ in row["observations"]]) for row in rows])


def read(state,items):
    return call(state["gene"],"read",items,state["links"])


def addresses(board):
    # Plane position, not chronological rank, identifies the input bit.
    banks=[[] for _ in range(3)]
    where={i:j%3 for j,(i,_) in enumerate(board["brain"]["face"])}
    for k,(i,j,axis,_) in enumerate(board["brain"]["edges"]):
        if axis:
            banks[where[i%27]].append(k)
    return banks


def transplant(host,donor,bank):
    """Diagnostic intervention. Transfer conductance, never motor weights or waves."""
    if bank not in ("side","facts","all"):
        raise ValueError("unknown contact group")
    if host["gene"]!=donor["gene"] or host["links"]!=donor["links"]:
        raise ValueError("graft requires identical frozen pupils")
    board=dna.grow(host["gene"])
    for state in (host,donor):
        if ("practice" in state or any(state["field"]["x"]+state["field"]["v"])
                or len(state["field"]["load"])!=len(board["brain"]["edges"])):
            raise ValueError("graft requires isolated memory")
    a,b,c=addresses(board)
    indices={"side":a,"facts":b+c,"all":a+b+c}[bank]
    v=host["field"]["load"].copy()
    for i in indices:
        v[i]=donor["field"]["load"][i]
    return dict(host,field=dict(host["field"],load=v))


def measure(seed,arm="varied",special=False):
    a,b=(noops if special else partition)(seed)
    def align(rows):
        return [dict(row,observations=[2*row["start"],*row["observations"][1:]]) for row in rows]
    a,b=align(a),align(b)
    gene=dna.memory(seed,arm)
    state,_=train(gene,a,mode="dense")
    loads=codes(gene,b,seed+8300)
    plain=codes(gene,b,0)
    assert loads==plain
    board=dna.grow(gene)
    banks=addresses(board)
    axes=sorted(sum(banks,[]))
    assert len(axes)==54
    rng=random.Random(seed+8400)
    waits=[[rng.randrange(32),rng.randrange(32)] for _ in b]
    def pack(v,i,**kw):
        return dict(load=v,gaps=waits[i],**kw)
    normal=[pack(v,i) for i,v in enumerate(loads)]
    quiet=[dict(load=v,gaps=[0,0]) for v in plain]
    frozen=[dict(e,hold=True) for e in normal]
    neutral=[pack([.5 if k in axes else 0 for k in range(len(v))],i) for i,v in enumerate(loads)]
    # Rotate full paired sites together to preserve the conductance histogram.
    rotated=[]
    for i,v in enumerate(loads):
        changed=v.copy()
        for plane in (axes[:27],axes[27:]):
            for x,y in zip(plane,plane[1:]+plane[:1]):
                changed[x]=v[y]
        rotated.append(pack(changed,i))
    arms=dict(live=normal,immediate=quiet,hold=frozen,neutral=neutral,rotate=rotated)
    replies=iter(read(state,sum(arms.values(),[])))
    actual={k:[next(replies) for _ in b] for k in arms}
    assert actual["live"]==actual["immediate"]
    report={k:score(b,v) for k,v in actual.items()}
    report["distinct"]=len(set(map(tuple,loads)))
    report["max_idle"]=max(map(max,waits))
    pairs=[]
    for i,j in itertools.combinations(range(len(b)),2):
        x,y=b[i],b[j]
        if x["observations"][-1]!=y["observations"][-1] or x["answers"]==y["answers"]:
            continue
        strict=x["answers"][0]==y["answers"][0] and x["edits"][-1]==y["edits"][-1]
        pairs.append((i,j,strict))
    report["matched"]=len(pairs)
    report["both"]=sum(all(actual["live"][k]==b[k]["answers"] for k in (i,j))
                       for i,j,_ in pairs)
    report["strict"]=sum(int(t) for i,j,t in pairs)
    interventions=[]
    for i,j,strict in pairs:
        for host,donor in ((i,j),(j,i)):
            for kind,idx in (("all",axes),("side",banks[0]),("facts",banks[1]+banks[2])):
                v=loads[host].copy()
                for k in idx:
                    v[k]=loads[donor][k]
                interventions.append((host,donor,kind,strict,pack(v,host)))
    transplants=read(state,[x[-1] for x in interventions])
    counts=dict(full=0,older=0,side=0,facts=0,side_changed=0,facts_changed=0)
    example=None
    for (i,j,kind,strict,_),reply in zip(interventions,transplants,strict=True):
        x,y=b[i]["answers"],b[j]["answers"]
        if kind=="all":
            assert reply==actual["live"][j]
        if actual["live"][i]!=x or actual["live"][j]!=y:
            continue
        if kind=="all":
            counts["full"]+=int(reply==y)
            if strict and reply==y:
                counts["older"]+=1
                if example is None:
                    example=dict(host=b[i],donor=b[j],host_wait=waits[i],donor_wait=waits[j],
                                 host_load=[loads[i][k] for k in axes],
                                 donor_load=[loads[j][k] for k in axes],graft=reply)
        elif strict:
            desired=[p[:2]+q[2:] if kind=="side" else q[:2]+p[2:] for p,q in zip(x,y)]
            counts[kind]+=int(reply==desired)
            counts[kind+"_changed"]+=int(reply==desired and desired!=x)
    report.update(transfers=counts,example=example)
    # A checkpoint taken after input has no transcript, motor input or clock.
    state["field"]["load"]=loads[0]
    assert not any(state["field"]["x"]+state["field"]["v"])
    first=session(gene,[dict(observations=[],count=1)],state)
    last=session(gene,[dict(observations=[],count=1,delay=53)],first["saved"])
    assert first["results"][0]+last["results"][0]==actual["live"][0]
    if not special and arm=="varied":
        rows=align(cases(3))
        waves=codes(gene,rows,seed+8500)
        report["deep"]=score(rows,read(state,[dict(load=v,gaps=[0]*3) for v in waves]))
    return report,state


def coverage(folder,seeds=SEEDS):
    folder.mkdir(parents=True,exist_ok=True)
    for seed in seeds:
        for name in ("grid","coarse","grid-noops"):
            report,state=measure(seed,name.split("-")[0],name=="grid-noops")
            with (folder/f"{seed}-{name}.json").open("x") as f:
                json.dump(report,f,indent=2)
            if name=="grid":
                with (folder/f"{seed}-grid-pupil.json").open("x") as f:
                    json.dump(state,f,separators=(",",":"))
            print(seed,name,report["live"]["whole"],report["both"],flush=True)


def run(folder,seeds=SEEDS):
    folder.mkdir(parents=True,exist_ok=True)
    for seed in seeds:
        for name in ("varied","uniform","ternary","noops"):
            report,state=measure(seed,"varied" if name=="noops" else name,name=="noops")
            if name in ("varied","noops"):
                with (folder/f"{seed}-{name}-pupil.json").open("x") as f:
                    json.dump(state,f,separators=(",",":"))
            with (folder/f"{seed}-{name}.json").open("x") as f:
                json.dump(report,f,indent=2)
            print(seed,name,report["live"]["whole"],report["both"],report["strict"],
                  report["transfers"],flush=True)


if __name__=="__main__":
    import sys
    run(Path(sys.argv[1]))
    coverage(Path(sys.argv[1]))
