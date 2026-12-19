"""Reopen the paid eye with learned local vision. Never alter the pen."""
import random
from .ink_eye import ink_eye, team, session, SEEDS, HOME, save, load, pictures


def examples(seed):
    rng=random.Random(seed+6250)
    deck=[]
    # Single cross strokes only. Adjacent two-pixel overlap stays withheld.
    for _ in range(120):
        for landed in (0,1):
            p=[0.0]*5
            if rng.randrange(3):
                p[rng.randrange(5)]=.8
            deck.append([[min(1,x+.8*landed) for x in p],landed])
    return deck


def main():
    for seed in SEEDS:
        b=ink_eye.grow(ink_eye.focus(seed))
        prior=load(f"eye-{seed}")
        focus=session(b,[dict(examples=examples(seed))])[0]
        parent=load(f"piece-{seed}")
        base=dict(goal=pictures()[1],hand=parent["school"]["state"],
                  saved=prior["state"],eyes=team(seed),focus=focus)
        scenes=[prior["rows"][j]["scene"] for j in (0,7,14,21,24,25,26)]
        scenes.extend(dict(scenes[0],dry=j,alarm=14,fault=1+j%2)
                      for j in range(1,14) if j not in (3,7,11))
        jobs=[dict(base,scene=s) for s in scenes]
        rows=session(b,jobs)
        assert session(ink_eye.grow(b["gene"]),jobs[3:4])==rows[3:4]
        for row in rows:
            row["exact"]=row["paper"]==parent["test"]["paper"]
        print(seed,[r["exact"] for r in rows],flush=True)
        save(HOME/f"focus-{seed}.json",dict(gene=b["gene"],focus=focus,rows=rows))


if __name__=="__main__":
    main()
