"""Transfer a shared fixation contact from isolated strips to a drying rock."""
import random
from mendel import gaze
from .ink_eye import load, pictures, HOME, save, SEEDS
from .sketch import run


def examples(seed):
    rng=random.Random(31000+seed)
    samples=[]
    for _ in range(350):
        for dry,mask in [(0,0),(0,1),(1,0),(1,0)]:
            p=[.8*(1-dry)]*5
            if dry and rng.random()<.5:
                p[rng.randrange(5)]=.8
            if mask:
                p[0]=p[4]=0
            samples.append([p,dry])
    rng.shuffle(samples)
    return samples


def cases():
    def scene(i,j,mode="live",budget=17,mask="ends"):
        return dict(dry=i,alarm=j,mode=mode,budget=budget,mask=mask)
    out=[]
    for i in range(14):
        j=(i+7)%14
        out.extend([scene(i,j),scene(i,j,"nib"),scene(i,j,"reverse"),
                    scene(i,j,"fixed"),scene(i,j,"split"),scene(i,j,"live",16),
                    scene(i,j,"live",17,"pair"),scene(i,j,"swap",17,"pair")])
    return out+[scene(-1,-1)]


def base(seed):
    return dict(hand=load(f"piece-{seed}")["school"]["state"],
                saved=load(f"eye-{seed}")["state"],focus=load(f"focus-{seed}")["focus"],
                goal=pictures()[1])


def session(b,jobs):
    return run(b,jobs,outline=True,ink_eye=True,gaze=True)


def main():
    for seed in SEEDS:
        gene=gaze.write(seed)
        b=gaze.grow(gene)
        common=base(seed)
        weights=session(b,[dict(common,centre=c,deck=examples(seed)) for c in (False,True)])
        jobs=[dict(common,centre=c,weights=w,cases=cases())
              for c,w in [(True,None),(False,weights[0]),(True,weights[1])]]
        runs=session(b,jobs)
        assert session(gaze.grow(gene),jobs[-1:])==runs[-1:]
        for label,result in zip(("birth","ends","middle"),runs):
            assert result["reference"]==load(f"piece-{seed}")["test"]["paper"]
            rows=result["trials"]
            print(seed,label,[sum(r["error"]==0 for r in rows[i:-1:8]) for i in range(8)],
                  "first", [r["events"][0]["index"] if r["events"] else -1 for r in rows[:-1:8]],
                  "clean",rows[-1]["left"],flush=True)
            for r in rows:
                assert r["left"]==r["scene"]["budget"]-14-len(r["events"])>=0
            # Keep full traces for representative failures and intervention pairs.
            for j,r in enumerate(rows):
                if j%8 not in (0,6,7):
                    del r["initial"],r["paper"]
                    for e in r["events"]:
                        e.pop("bids",None)
        save(HOME/f"gaze-{seed}.json",dict(gene=gene,weights=weights,runs=runs))


if __name__=="__main__":
    main()
