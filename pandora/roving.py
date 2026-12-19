"""Extend the local lens and test later failures with the hand in motion."""
import random
from itertools import combinations
from .gaze import SEEDS, HOME, save, load, base, gaze, session, cases


def crossing(seed):
    examples=[]
    # No rock, stroke addresses or desired movements in these examples.
    for k in range(3):
        for points in combinations(range(5),k):
            for landed in (0,1):
                p=[min(1,.8*(landed+int(i in points))) for i in range(5)]
                examples.append([p,landed])
    return random.Random(seed).sample(examples*20,len(examples)*20)


def trials():
    for dry,alarm,when in [(0,6,9),(6,0,9),(2,7,10),(7,2,10),(3,9,12),(9,3,12)]:
        for mode,mask,budget in [("live","ends",17),("live","pair",17),
                                 ("swap","pair",17),("live","pair",16),
                                 ("tipOnly","pair",17)]:
            yield dict(dry=dry,alarm=alarm,when=when,mode=mode,mask=mask,budget=budget)


def main():
    for seed in SEEDS:
        prior=load(f"gaze-{seed}")
        board=gaze.grow(prior["gene"])
        lens=session(board,[dict(lens=crossing(seed))])[0]
        args=dict(base(seed),weights=prior["weights"][1],focus=lens,centre=True)
        jobs=[dict(args,cases=cases())]+[dict(args,interrupt=c) for c in trials()]
        still,*rows=session(board,jobs)
        assert session(gaze.grow(prior["gene"]),jobs[2:4])==rows[1:3]
        exact=[sum(r["error"]==0 for r in still["trials"][j:-1:8]) for j in range(8)]
        print(seed,"still",exact,flush=True)
        for row in rows:
            row["exact"]=row["paper"]==still["reference"]
            assert row["left"]==row["scene"]["budget"]-sum(e["kind"]!="fade" for e in row["events"])>=0
        print("during",[sum(r["exact"] for r in rows[j::5]) for j in range(5)],
              [[e["index"] for e in r["events"] if e["kind"]=="look"] for r in rows[1::5]],flush=True)
        save(HOME/f"roving-{seed}.json",dict(lens=lens,exact=exact,rows=rows))


if __name__=="__main__":
    main()
