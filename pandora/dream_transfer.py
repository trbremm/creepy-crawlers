"""Learn the search prior from actual probes in disjoint pilot rooms."""
import sys
from itertools import permutations, product, combinations
from pathlib import Path
from .dream_search import dream_search, offline, save, SCHOOL, SEEDS, BUDGET, actions

LATE=("111","101","100","110")


def study(seed,pilot,worlds):
    board=dream_search.grow(dream_search.write(seed))
    start,=offline(board,[dict(rows=[list(map(int,r)) for r in SCHOOL])])
    rate=dict(rate=True)
    acquired,total=offline(board,[dict(saved=start,episodes=pilot,cut=cut)
                                   for cut in (rate,{})],"transfer")
    arms={}
    for name,memory,cut in [("frozen",start,rate),("personal",acquired["saved"],rate),
                            ("sum",total["saved"],{}),("deep",start,dict(deep=True))]:
        arms[name]=offline(board,[dict(saved=memory,budget=BUDGET,rooms=w,cut=cut)
                                  for w in worlds],True)
    idx={w:i for i,w in enumerate(worlds)}
    arms["yoked"]=offline(board,[dict(saved=acquired["saved"],rooms=w,budget=BUDGET,
        replay=actions(arms["personal"][idx[w[1:]+w[:1]]])) for w in worlds],True)
    used={(a["i"],tuple(sorted(a["keys"]))) for runs in arms.values() for x in runs for a in x["log"]}
    qs=[dict(i=i,keys=next(c for c in combinations(range(5),n) if (i,c) not in used))
        for i in range(4) for n in (2,3,4)]
    scores={}
    for name,runs in arms.items():
        guesses=offline(board,[dict(saved=x["saved"],questions=qs) for x in runs])
        hits=[sum(int(v)==y for v,y in zip("".join(w),p,strict=True))
              for w,p in zip(worlds,guesses,strict=True)]
        scores[name]=dict(exact=hits.count(12),correct=sum(hits),hits=hits)
        print(seed,name,hits.count(12),sum(hits),flush=True)
    return dict(acquired=acquired,total=total,scores=scores,questions=qs)


if __name__=="__main__":
    pilot=list(permutations(LATE))
    worlds=[w for w in product(LATE,repeat=4) if w not in pilot]
    save(Path(sys.argv[1])/"transfer.json",dict(pilot=pilot,worlds=worlds,
         runs={s:study(s,pilot,worlds) for s in SEEDS}))
