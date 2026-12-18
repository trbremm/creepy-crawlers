"""Run python -m pandora.escher_wings OUT from the root."""
from itertools import product
import json
from pathlib import Path
import random
import sys
import subprocess
from mendel import escher, cajal
from .escher_vision import session, WORKER, ROOT, SEEDS, node_env
from .escher_mosaic import save

BITS = list(product((0,1),repeat=2))


def examples():
    # Supervised socket lessons, no pictures. 0 is the resting port.
    return {
        "pair":[((a,b),2*a+b) for a,b in BITS],
        "pool":[((a,b),int(a or b)) for a,b in BITS],
        "axis":[((a,b),0 if a==b else 1 if b else 2) for a,b in BITS],
        "route":[((a,b,s),0 if a==b else 1+s+2*b)
                 for a,b in BITS for s in (0,1)],
        "mark":[((a,),a) for a in range(2)],
        "join":[((a,b),a*b) for a,b in BITS],
    }


def retina(bits):
    eye=[0]*25
    for site,value in zip((6,8,16,18),bits):
        eye[site]=value
    return eye


def grow(seed,out):
    gene=escher.retina(seed)
    board=escher.grow(gene)
    def lesson(rows):
        rng=random.Random(seed)
        probes=[retina(x) for x,_ in rows]
        return dict(probes=probes,lessons=[(probes[i],rows[i][1]) for _ in range(100)
                    for i in rng.sample(range(len(rows)),len(rows))])
    school=examples()
    result=session(board,[lesson(rows) for rows in school.values()])
    practice={k:r["tests"] for k,r in zip(school,result)}
    print(seed,practice,flush=True)
    return save(out/f"{seed}-memory.json",dict(gene=gene,
                memory={k:r["state"] for k,r in zip(school,result)}, practice=practice))


def worker(spec,jobs):
    board=escher.grow(spec["gene"])
    escher.say_back(board)
    files=["pandora/escher_wings.mjs","volumes/escher.mjs","volumes/voice.mjs"]
    script=WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],
         "--input-type=module","-e",script]
    reply=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
           input=cajal.canonical(dict(board=board,jobs=[dict(job,memory=spec["memory"]) for job in jobs])).encode()))
    assert not reply["attempts"]
    return reply["results"]


def stretch(row,factor):
    # Independent reference, fill closed intervals of consecutive marks.
    result=[0]*((len(row)-1)*factor+1)
    for i,bit in enumerate(row):
        if bit:
            start=(i-1)*factor if i and row[i-1] else i*factor
            for j in range(start,i*factor+1):
                result[j]=1
    return result


def wing(n):
    rows=[]
    for y in range(10):
        left=abs(4-y)//2
        right=n-(y*y*n//120)
        rows.append([int(left<=i<=right and
            (i in (left,right) or y in (0,9) or (3*i+2*y)%7<2 or
             ((4*i-3*n)**2*4+(y-4)**2*n*n < 3*n*n))) for i in range(n+1)])
    return rows+[[int(i==n//2) for i in range(n+1)]]


def cases():
    for n in (8,16,32):
        rng=random.Random(301+n)
        for style in ("wing","scales"):
            rows=wing(n) if style=="wing" else [[rng.randrange(2) for _ in range(n+1)] for _ in range(6)]
            badge=[rng.randrange(2) for _ in range(n+1)]
            assert badge!=badge[::-1] and any(r!=r[::-1] for r in rows)
            for factor in (1,2,4):
                for sign in (1,-1):
                    yield dict(style=style,n=n,factor=factor,sign=sign,
                               frame=dict(rows=rows,span=n*factor,badge=badge,
                                          witness=stretch(badge[::sign],factor)),
                               target=[stretch(r[::sign],factor) for r in rows])


def evaluate(spec,records,out):
    frames=[r["frame"] for r in records]
    hidden=[dict(f,witness=[0]*(f["span"]+1)) for f in frames]
    cuts={"live":{}, "no_axis":{"mute":"axis"}, "no_join":{"mute":"join"},
          "no_mark":{"mute":"mark"}, "top":{"depth":0},"fine":{"depth":2}}
    jobs=[dict(frames=frames,cut=cut) for cut in cuts.values()]+[dict(frames=hidden)]
    trace=dict(zip([*cuts,"hidden"],worker(spec,jobs),strict=True))
    assert worker(spec,[jobs[0]])[0]==trace["live"]
    seed=spec["gene"]["seed"]
    save(out/f"{seed}-trace.json",trace)
    scores={}
    for mode,output in trace.items():
        exact=[p["ink"]==r["target"] for p,r in zip(output,records,strict=True)]
        scores[mode]=dict(sheets=sum(exact),pairs=sum(a and b for a,b in zip(exact[::2],exact[1::2])),
            abstain=sum(p["plan"]["choice"]==0 for p in output),
            axes=sum(p["plan"]["choice"]==(1 if r["sign"]==1 else 2) for p,r in zip(output,records)))
    print(seed,scores,flush=True)
    return scores


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    specs=[grow(seed,out) for seed in SEEDS]
    records=save(out/"cases.json",list(cases()))
    save(out/"scores.json",{s["gene"]["seed"]:evaluate(s,records,out) for s in specs})
