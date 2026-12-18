"""One-column shutter school. Everything below the worker boundary is offline."""
import argparse
import json
from pathlib import Path
import random
import subprocess

from mendel import cajal, escher
from .cajal_school import ROOT, WORKER, SEEDS
from .escher_school import node_env, dump

FILES=["pandora/escher_seam.mjs","volumes/escher.mjs","volumes/voice.mjs"]
MODES=["blind","intact","denied","leftCut","rightCut","swap","stale","wrongAddress","invert","split"]


def offline(gene,jobs):
    board=escher.grow(gene)
    assert escher.say_back(board)==gene
    command=["node","--permission",*["--allow-fs-read="+f for f in FILES],
             "--input-type=module","-e",WORKER.replace("pandora/cajal_school.mjs",FILES[0])]
    result=json.loads(subprocess.check_output(command,cwd=ROOT,env=node_env(),
                      input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not result["attempts"] and len(result["results"])==len(jobs)
    return result["results"]


def patch(rng,row,short=False,fresh=False):
    # Local x=4 touches the shutter, on either side. Uniform sensor noise.
    strength=rng.uniform(.55,.78) if fresh else rng.uniform(.72,.93)
    pose=rng.choice((-1,1))
    cells=[]
    for y in range(5):
        for x in range(5):
            bend=pose if fresh and x<2 else 0
            active=row and y+1==row+bend and not(short and x==4)
            cells.append(round(rng.uniform(0,.15 if fresh else .06)+(strength if active else 0),4))
    return cells


def varied(seed):
    # Same number of lessons. Vary the approach independently of the contact.
    rng=random.Random(seed+8100)
    rows=[]
    for i in range(2400):
        row=rng.randrange(1,6)
        gap=i%4==0
        level=rng.uniform(.48,.92)
        path=[row-1]
        for x in range(4):
            path.append(max(0,min(4,path[-1]+rng.choice([-1,0,0,1]))))
        eye=[min(1,rng.uniform(0,.17)+level*(y==path[4-x] and not (gap and x==4)))
             for y in range(5) for x in range(5)]
        rows.append([eye,0 if gap else row])
    rng.shuffle(rows)
    return rows


def lessons(seed,calibrate=False):
    rng=random.Random(seed)
    eye=[]
    for i in range(2400):
        row=rng.randrange(1,6)
        short=i%4==0
        if i%11==0:
            row=0
        eye.append([patch(rng,row,short),0 if short else row])
    # Calibration with ideal contact pulses. Omit an entire offset family.
    blind,reader=[],[]
    for _ in range(48):
        for l in range(6):
            for r in range(6):
                if l and r==l%5+1:
                    continue
                if l==r and l:
                    blind.extend([[[l,r],l]]*4)
                    reader.extend([[[l,r],5+l]]*4)
                    for _ in range(3):
                        reader.append([[l,r,rng.uniform(0,.08)],0])
                        reader.append([[l,r,rng.uniform(.92,1)],l])
                else:
                    blind.append([[l,r],0])
                    reader.append([[l,r],0])
    for rows in (eye,blind,reader):
        rng.shuffle(rows)
    return dict(eye=varied(seed) if calibrate else eye,blind=blind,reader=reader)


def teach(seed,path,calibrate=False):
    gene=escher.contrast(seed)
    streams=lessons(seed,calibrate)
    parts=list(streams)
    whole=offline(gene,[dict(practice=s) for s in streams.values()])
    early=offline(gene,[dict(practice=s[:len(s)//2]) for s in streams.values()])
    late=offline(gene,[dict(saved=e["state"],practice=s[len(s)//2:])
                       for e,s in zip(early,streams.values())])
    for w,e,l in zip(whole,early,late):
        assert w["state"]==l["state"] and w["actions"]==e["actions"]+l["actions"]
    dump(path,dict(gene=gene,saved={k:r["state"] for k,r in zip(parts,whole)}))


def exam(seed=6173):
    rng=random.Random(seed)
    scenes=[]
    for repeat in range(16):
        for row in range(1,6):
            left=patch(rng,row,fresh=True)
            right=patch(rng,row,fresh=True)
            def add(name,a,b,target,ends):
                hidden=[0]*5
                if target:
                    hidden[target-1]=1
                scenes.append((dict(a=a,b=b,hidden=hidden),name,target,ends,(repeat,row)))
            add("line",left,right,row,[row,row])
            add("twin",left,right,0,[row,row])
            other=row%5+1
            add("offset",left,patch(rng,other,fresh=True),0,[row,other])
            short=patch(rng,row,short=True,fresh=True)
            add("short",left,short,0,[row,0])
            add("reverse",short,right,0,[0,row])
    rng.shuffle(scenes)
    return scenes


def grade(examples,records):
    counts={}
    for name in ("line","twin","offset","short","reverse"):
        pairs=[(r,y) for (_,kind,y,_,_),r in zip(examples,records,strict=True) if kind==name]
        expected=[5+ends[0] if kind in ("line","twin") else 0
                  for _,kind,_,ends,_ in examples if kind==name]
        counts[name]=dict(first_correct=sum(r[0]==e for (r,y),e in zip(pairs,expected)),
                          correct=sum(last==y for (_,_,last),y in pairs),
                          ink=sum(1<=last<=5 for (_,_,last),y in pairs),
                          requests=sum(6<=first<=10 for (first,_,_),y in pairs),
                          samples=sum(v is not None for (_,v,_),y in pairs),
                          unresolved=sum(last>5 for (_,_,last),y in pairs))
    return counts


def simple(scene,one=False):
    # Explicit comparator with the same one-pixel budget.
    def end(p):
        col=p[4::5]
        return col.index(max(col))+1 if max(col)>.5 else 0
    a,b=end(scene["a"]),end(scene["b"])
    if (one or a==b) and a:
        v=scene["hidden"][a-1]
        return [5+a,v,a if v else 0]
    return [0,None,0]


def check(path,examples):
    checkpoint=json.loads(path.read_bytes())
    raw=[s for s,*_ in examples]
    job=dict(saved=checkpoint["saved"],scenes=raw,controls=MODES)
    result,=offline(checkpoint["gene"],[job])
    # The first move and messages must survive changing only the secret column.
    alternate=[dict(s,hidden=[1-v for v in s["hidden"]]) for s in raw]
    replay,flip=offline(checkpoint["gene"],[dict(job,controls=["intact"]),
        dict(job,scenes=alternate,controls=["intact"])])
    rows=result["records"]
    assert result["packets"]==replay["packets"]==flip["packets"]
    assert rows["intact"]==replay["records"]["intact"]
    assert [r[0] for r in rows["intact"]]==[r[0] for r in flip["records"]["intact"]]
    assert rows["invert"]==flip["records"]["intact"]
    for mode in ("blind","denied"):
        twins={}
        for (_,kind,_,_,key),r in zip(examples,rows[mode]):
            if kind in ("line","twin"):
                assert twins.setdefault(key,r)==r
        assert len(twins)==80
        assert all(v is None for _,v,_ in rows[mode])
    # Ideal addresses are supplied only in a separate diagnostic run.
    given=[dict(s,ideal=ends) for s,_,_,ends,_ in examples]
    ideal,=offline(checkpoint["gene"],[dict(job,scenes=given,controls=["ideal"])])
    rows["ideal"]=ideal["records"]["ideal"]
    report={k:grade(examples,v) for k,v in rows.items()}
    report["sender_correct"]=sum(x==y for (_,_,_,target,_),pair in zip(examples,result["packets"])
                                 for x,y in zip(pair,target))
    for mode in ("intact","blind","leftCut","rightCut"):
        print(path.stem,mode,[r["correct"] for r in report[mode].values()],flush=True)
    return report,result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--replay",action="store_true")
    parser.add_argument("--varied",action="store_true")
    parser.add_argument("--fresh",action="store_true")
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    examples=exam(99041 if args.fresh else 6173)
    if args.fresh:
        args.replay=True
    report=dict(per_group=80,reference=grade(examples,[simple(s) for s,*_ in examples]),runs=[])
    report["one_end"]=grade(examples,[simple(s,True) for s,*_ in examples])
    for seed in SEEDS:
        path=args.out/f"seed-{seed}.json"
        if not args.replay:
            teach(seed,path,args.varied)
        row,result=check(path,examples)
        report["runs"].append(dict(seed=seed,**row))
        if seed==11 and not args.replay:
            dump(args.out/"trace.json",[dict(kind=kind,scene=s,goal=y,packets=result["packets"][i],
                actions={k:v[i] for k,v in result["records"].items()})
                for i,(s,kind,y,ends,key) in enumerate(examples) if key==(0,3)])
    if args.fresh:
        dump(args.out/"fresh.json",report)
    elif args.replay:
        assert report==json.loads((args.out/"results.json").read_bytes())
    else:
        dump(args.out/"results.json",report)


if __name__=="__main__":
    main()
