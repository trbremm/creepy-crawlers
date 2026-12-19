"""Spend one shared purse on pen actions and Seebug inspections."""
import random
from mendel import escher, ink_eye
from .sketch import HOME, SEEDS, run, save, pictures
from .outline_plate import load


def train(seed):
    rng=random.Random(seed+8301)
    deck=[]
    for _ in range(260):
        block=[[i,j,c] for i in range(2) for j in (0,0,1,2) for c in (.2,.8)]
        rng.shuffle(block)
        deck.extend(block)
    return deck


def session(b,jobs):
    return run(b,jobs,outline=True,ink_eye=True)


def team(seed):
    def eyes(states):
        return [dict(organ=escher.grow(escher.retina(s["seed"])),state=s) for s in states]
    return dict(broad=eyes(load(f"space-{seed}")["audit"]),local=eyes(load(f"piece-{seed}")["fine"]))


def main():
    for seed in SEEDS:
        parent=load(f"piece-{seed}")
        gene=ink_eye.write(seed)
        board=ink_eye.grow(gene)
        base=dict(hand=parent["school"]["state"],goal=pictures()[1])
        state=session(board,[dict(base,deck=train(seed))])[0]
        jobs=[]
        for dry,alarm,fault in [(14,5,1),(3,10,2),(7,1,1),(11,12,2)]:
            for mode,budget,price in [("live",17,1),("never",17,1),("always",17,1),
                                      ("sham",17,1),("cut",17,1),("live",16,1),("live",17,4)]:
                scene=dict(mode=mode,budget=budget,price=price,dry=dry,alarm=alarm,fault=fault)
                jobs.append(dict(base,saved=state,eyes=team(seed),scene=scene))
        jobs.append(dict(jobs[0],scene=dict(jobs[0]["scene"],dry=0,alarm=0)))
        rows=session(board,jobs)
        assert session(ink_eye.grow(gene),jobs[:1])==rows[:1]
        goal=parent["test"]["paper"]
        keys=("ink","dry","look","retry")
        for r in rows:
            r["counts"]=[sum(e["kind"]==k for e in r["events"]) for k in keys]
            r["error"]=round(sum(abs(x-y) for x,y in zip(r["paper"],goal)),4)
        print(seed,[(r["counts"],r["error"]) for r in rows[:7]],flush=True)
        print("exact", [sum(r["error"]==0 for r in rows[i:-1:7]) for i in range(7)],rows[-1]["counts"],flush=True)
        save(HOME/f"eye-{seed}.json",dict(gene=gene,state=state,rows=rows))


if __name__=="__main__":
    main()
