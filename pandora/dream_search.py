"""Offline search school. python -m pandora.dream_search OUT"""
import json
import subprocess
import sys
from itertools import product, combinations
from pathlib import Path
from mendel import dream_search, cajal
from .causal_dream import WORKER, ROOT, SEEDS, node_env, save

# A lit singleton is the starting condition. Responses for 2, 3 and 4 keys.
FAMILY=("111","000","010","011")
SCHOOL=["111"]*6+["000"]*2+["010","011"]
BUDGET=6


def offline(board,jobs,world=False):
    if board!=dream_search.grow(board["search"]):
        raise ValueError("unapproved body")
    files=["volumes/dream_search.mjs","volumes/voice.mjs"]
    if world=="transfer":
        files[:0]=["pandora/dream_transfer.mjs","pandora/dream_search.mjs"]
    elif world:
        files.insert(0,"pandora/dream_search.mjs")
    else:
        assert all(set(j) in ({"rows"},{"saved","questions"}) for j in jobs)
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],
         "--input-type=module","-e",WORKER.replace("pandora/cajal_school.mjs",files[0])]
    data=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not data["attempts"]
    return data["results"]


def fixed(worlds):
    # All legal prefix allocations, including any room ordering.
    scores={}
    for plan in product(range(4),repeat=4):
        if sum(plan)!=BUDGET:
            continue
        def exact(w):
            return all(all(v==(r[n-1] if n else "1") for v in r[n:]) for r,n in zip(w,plan))
        scores[str(plan)]=sum(map(exact,worlds))
    return max(scores.values())


def actions(x):
    return [dict(i=a["i"],keys=a["keys"]) for a in x["log"]]


def trial(seed,worlds):
    board=dream_search.grow(dream_search.write(seed))
    trained,blank=offline(board,[dict(rows=[list(map(int,r)) for r in rows]) for rows in [SCHOOL,[]]])
    def play(cut={},memory=trained):
        return offline(board,[dict(rooms=w,budget=BUDGET,saved=memory,cut=cut) for w in worlds],True)
    late,=offline(board,[dict(rows=[list(map(int,r)) for r in ["111","101","100","110"]])])
    own=play()
    arms={"branch":own,"rate":play({"rate":True}),"lateRate":play({"rate":True},late),"lateSchool":play(memory=late),"wide":play({"wide":True}),"deep":play({"deep":True}),
          "one":play({"myopic":True}),"silent":play({"silent":True}),
          "misroute":play({"misroute":True}),"blank":play(memory=blank)}
    index={w:i for i,w in enumerate(worlds)}
    arms["rateYoked"]=offline(board,[dict(rooms=w,saved=trained,budget=BUDGET,
        replay=actions(arms["rate"][index[w[1:]+w[:1]]])) for w in worlds],True)
    arms["yoked"]=offline(board,[dict(rooms=w,saved=trained,budget=BUDGET,
        replay=actions(own[index[w[1:]+w[:1]]])) for w in worlds],True)
    result={}
    # Reserve one unseen physical subset per width and room, common to every arm.
    qs=[]
    for i in range(4):
        for size in (2,3,4):
            used={tuple(sorted(a["keys"])) for runs in arms.values() for x in runs
                  for a in x["log"] if a["i"]==i}
            keys=next(c for c in combinations(range(5),size) if c not in used)
            qs.append(dict(i=i,keys=keys))
    for label,runs in arms.items():
        preds=offline(board,[dict(saved=x["saved"],questions=qs) for x in runs])
        hits=[]
        for w,x,p in zip(worlds,runs,preds,strict=True):
            assert len(x["log"])==BUDGET
            assert all(a["error"]==int(a["before"]!=a["value"]) for a in x["log"])
            hits.append(sum(int(v)==y for v,y in zip("".join(w),p,strict=True)))
        result[label]=dict(exact=hits.count(12),correct=sum(hits),hits=hits)
        print(seed,label,hits.count(12),sum(hits),flush=True)
    assert all(not any(sum(x["saved"]["traces"],[])) for x in play({"split":True}))
    assert all(not x["log"] for x in play({"motor":True}))
    # Restore after three probes with the original remaining horizon.
    mid=offline(board,[dict(rooms=w,budget=3,saved=trained,replay=actions(x)[:3])
                       for w,x in zip(worlds,own)],True)
    end=offline(board,[dict(rooms=w,start=3,budget=BUDGET,saved=x["saved"])
                       for w,x in zip(worlds,mid)],True)
    assert all(a["saved"]==b["saved"] and a["log"][3:]==b["log"] for a,b in zip(own,end))
    return dict(rateLogs=[actions(x) for x in arms["rate"]],late=late,trained=trained,questions=qs,arms=result,logs=[x["log"] for x in own])


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    for name,family in [("primary",FAMILY),("late",("111","101","100","110"))]:
        if len(sys.argv)>2 and name!=sys.argv[2]:
            continue
        worlds=list(product(family,repeat=4))
        print(name,"best fixed",fixed(worlds),flush=True)
        save(out/(name+".json"),dict(worlds=worlds,bestFixed=fixed(worlds),
             runs={s:trial(s,worlds) for s in SEEDS}))
