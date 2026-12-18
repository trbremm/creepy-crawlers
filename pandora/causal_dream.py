"""Intervention school. Run python -m pandora.causal_dream OUT."""
from itertools import product, permutations
from pathlib import Path
import json
import random
import subprocess
import sys
from mendel import causal_dream as mendel, cajal
from .escher_vision import ROOT, WORKER, SEEDS, node_env
from .escher_mosaic import save

MIND="volumes/causal_dream.mjs"
WORLD="pandora/causal_dream.mjs"


def offline(board,jobs,exam=False):
    mendel.check(board)
    files=[MIND,"volumes/voice.mjs"]
    if not exam:
        files.insert(0,WORLD)
    if exam:
        assert all(set(j)<=set(("saved","questions","cut")) for j in jobs)
    script=WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],
         "--input-type=module","-e",script]
    out=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not out["attempts"] and len(out["results"])==len(jobs)
    return out["results"]


def trees():
    for parents in product(range(-1,4),repeat=4):
        if parents.count(-1)!=1:
            continue
        def rooted(i):
            for _ in range(4):
                i=parents[i]
                if i==-1:
                    return True
            return False
        if all(map(rooted,range(4))):
            yield dict(parents=list(parents),lags=[1]*4)


def questions(steps=3):
    return [dict(background=b,clamps=[int(k==i) if k in (i,j) else None for k in range(4)],
                 steps=steps) for b in (0,1) for i,j in permutations(range(4),2)]


def truth(world,q):
    # Independent verifier. Walk backward from each receiver to a
    # clamp or the common external source, debiting transit time.
    def at(i,t):
        while q["clamps"][i] is None:
            t-=world["lags"][i]
            i=world["parents"][i]
            if i<0 or t<0:
                return q["background"]
        return q["program"][t][i] if "program" in q else q["clamps"][i]
    return [[at(i,t) for i in range(4)] for t in range(1,q["steps"]+1)]


def totals(pred,worlds,qs):
    exact=unresolved=effects=hits=quiet=false=0
    for guesses,w in zip(pred,worlds,strict=True):
        for guess,q in zip(guesses,qs,strict=True):
            target=truth(w,q)
            exact+=guess==target
            unresolved+=any(None in row for row in guess)
            for x,y in zip(guess,target,strict=True):
                for i,c in enumerate(q["clamps"]):
                    if c is not None:
                        continue
                    if y[i]!=q["background"]:
                        effects+=1
                        hits+=x[i]==y[i]
                    else:
                        quiet+=1
                        false+=x[i] is not None and x[i]!=y[i]
    return dict(n=len(worlds)*len(qs),exact=exact,unresolved=unresolved,
                effects=effects,hits=hits,quiet=quiet,false=false)


def trial(out,seed,worlds,qs,tag="first",delays=1,rounds=1):
    gene=mendel.write(seed,delays)
    board=mendel.grow(gene)
    # Independently chosen background schedule, identical for matched worlds.
    rng=random.Random(seed+823)
    bg=[rng.randrange(2) for _ in range(4*rounds)]
    passive=offline(board,[dict(world=worlds[0],backgrounds=bg,mode="passive")])[0]
    start=passive["saved"]
    def explore(mode,cut=None):
        return offline(board,[dict(world=w,saved=start,mode=mode,backgrounds=bg,cut=cut or {})
                              for w in worlds])
    active=explore("active")
    shuffled=offline(board,[dict(saved=start,replay=r["log"]) for r in active])
    groups=dict(active=active,passive=[passive]*len(worlds),shuffle=shuffled,
                settled=explore("settled"),stuck=explore("stuck"),
                frozen=explore("active",dict(freeze=True)))
    states=save(out/f"{tag}-{seed}-contacts.json",dict(gene=gene,passive=passive,active=active))
    groups["active"]=states["active"]
    stats={}
    for mode,rows in [*groups.items(),("split",states["active"])]:
        jobs=[dict(saved=r["saved"],questions=qs,cut=dict(split=mode=="split")) for r in rows]
        pred=offline(board,jobs,True)
        if mode=="active":
            assert pred==offline(mendel.grow(states["gene"]),jobs,True)
            save(out/f"{tag}-{seed}-predictions.json",pred)
        stats[mode]=totals(pred,worlds,qs)
    print(tag,seed,{k:(v["exact"],v["unresolved"]) for k,v in stats.items()},flush=True)
    return stats


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    worlds=list(trees())
    assert len(worlds)==64
    qs=questions()
    save(out/"worlds.json",dict(worlds=worlds,questions=qs))
    save(out/"scores.json",{s:trial(out,s,worlds,qs) for s in SEEDS})
