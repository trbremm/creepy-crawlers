"""Paired memory exam. No class names or image at the readout."""
import argparse
import math
import json
from pathlib import Path
import random

from .escher_fine import SEEDS, capture, dump, escher, exposure, frozen, jobs_for, measure, save_memory, session, tree


def patterns():
    for k in range(1,7):
        for path in ([8*k+i for i in range(1,7)], [8*i+k for i in range(1,7)],
                     [8*i+i+k%3-1 for i in range(1,7)], [8*i+7-i+k%3-1 for i in range(1,7)]):
            for ink in (0,1):
                yield path,ink


QUADS=[[x+u+8*(y+v) for y in range(4) for x in range(4)] for v in (0,4) for u in (0,4)]


def subcues():
    return [[round(math.exp(-2*((x*4/3-u)**2+(y*4/3-v)**2)),6)
             for v in range(5) for u in range(5)] for y in range(4) for x in range(4)]


def quarters(board,jobs):
    # Route exactly the previous lesson stream to four independent subregions.
    local=subcues()
    address={tuple(p):i for i,p in enumerate(tree.sensors("spot-half"))}
    work=[]
    for job in jobs:
        rows=[(address[tuple(p)],a) for p,a in job["lessons"]]
        for block in QUADS:
            work.append(dict(lessons=[[local[block.index(i)],a] for i,a in rows if i in block]))
    assert sum(len(j["lessons"]) for j in work)==sum(len(j["lessons"]) for j in jobs)
    states=[r["state"] for r in session(board,work)]
    return dict(gene=board["gene"],states=states,code="quarters-half")


def read_quarters(saved,cut=None):
    assert saved["code"]=="quarters-half" and len(saved["states"])%4==0
    cues=subcues()
    rows=session(escher.grow(saved["gene"]),[dict(saved=s,probes=cues,cut=cut or {}) for s in saved["states"]])
    assert [r["state"] for r in rows]==saved["states"]
    assembled=[]
    for k in range(0,len(rows),4):
        tests=[None]*64
        for indices,r in zip(QUADS,rows[k:k+4]):
            for i,a in zip(indices,r["tests"],strict=True):
                tests[i]=a
        assembled.append(dict(tests=tests))
    return assembled


def pairs(seed,code,divide=False):
    rng=random.Random(seed)
    cues=tree.sensors(code)
    jobs=[]
    for path,ink in patterns():
        order=[j for _ in range(3) for j in rng.sample(range(64),64)]
        for line in (path,path[:2]+path[4:]):
            jobs.append(dict(lessons=[[cues[i],ink if i in line else 1-ink] for i in order]))
    board=escher.grow(escher.contrast(seed))
    if divide:
        runs=read_quarters(quarters(board,jobs))
    else:
        pupils=session(board,jobs)
        runs=session(board,[dict(saved=r["state"],probes=cues) for r in pupils])
    result=dict(pairs=len(runs)//2,continuous=0,broken=0,both=0,perfect=0,extra=0)
    for (path,ink),a,b in zip(patterns(),runs[::2],runs[1::2],strict=True):
        whole={i for i,v in enumerate(a["tests"]) if v==ink}
        gap={i for i,v in enumerate(b["tests"]) if v==ink}
        good=set(path)<=whole
        broken=gap.intersection(path)==set(path)-set(path[2:4])
        result["continuous"]+=good
        result["broken"]+=broken
        result["both"]+=good and broken
        result["perfect"]+=whole==set(path) and gap==set(path)-set(path[2:4])
        result["extra"]+=len(whole-set(path))+len(gap-set(path))
    return result


def full(out,small,divide=False):
    pixels=list(zip(*[small[k::3] for k in range(3)]))
    visible=list(range(len(pixels)))
    box=tree.pigments(pixels)
    labels=[tree.closest(p,box) for p in pixels]
    def grade(actions):
        # All cells are visible in practice. Score the full print on recall.
        r=measure(actions,box,pixels,visible)
        r["whole_error"]=r.pop("hidden_error")
        del r["hidden"],r["hidden_hits"]
        return r
    report=dict(quantized=grade(labels),runs=[])
    for seed in SEEDS:
        detector=json.loads((out/"textured"/f"eye-{seed}.json").read_bytes())
        chosen=frozen(detector,list(map(exposure,tree.patches(tree.gray(small)))))
        calls={i for i,a in enumerate(chosen) if a}
        gene=escher.contrast(seed)
        for code in (("spot-half",) if divide else ("spot","spot-half")):
            row=dict(seed=seed,code=code,calls=len(calls),patterns=pairs(seed,code,divide))
            jobs=jobs_for(seed,visible,labels,calls,code)
            if divide:
                row["code"]="quarters-half"
                for j,key in enumerate(("ordinary","random","eye")):
                    saved=quarters(escher.grow(gene),jobs[j::3])
                    saved["box"]=box
                    if seed==11 and key=="eye":
                        save_memory(out/"quarters.json",saved)
                        saved=json.loads((out/"quarters.json").read_bytes())
                    actions=tree.assemble([r["tests"] for r in read_quarters(saved)])
                    row[key]=grade(actions)
                    if seed==11:
                        tree.print_actions(out/f"quarters-{key}.png",actions,box)
                report["runs"].append(row)
                dump(out/"quarters-score.json",report)
                print(row,flush=True)
                continue
            trained=session(escher.grow(gene),jobs)
            for j,key in enumerate(("ordinary","random","eye")):
                saved=dict(code=code,gene=gene,box=box,states=[o["state"] for o in trained[j::3]])
                if key=="eye" and code=="spot-half" and seed==11:
                    save_memory(out/"full-memory.json",saved)
                    saved=json.loads((out/"full-memory.json").read_bytes())
                actions=tree.replay_tiles(saved)
                assert actions==tree.assemble([o["tests"] for o in trained[j::3]])
                row[key]=grade(actions)
                if seed==11:
                    tree.print_actions(out/f"full-{code}-{key}.png",actions,box)
            report["runs"].append(row)
            dump(out/"retention.json",report)
            print(row,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--quarters",action="store_true")
    args=parser.parse_args()
    full(args.out,capture(),args.quarters)
