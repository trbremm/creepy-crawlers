"""Recheck duration credit and compare ink damage on unseen paired rails."""
from .outline import largest, shape
from .outline_plate import load, replay
from .sketch import SEEDS, sketch, escher, run, pictures, save, HOME


def rails():
    # Move the middle column of a thick bridge to the side. Equal mass.
    for w in (12,14,16,18):
        for thickness in (1,2,3):
            x0=(24-w)//2
            dots={(x,y) for x in range(x0,x0+w) for y in range(4,14)
                  if x in (x0,x0+w-1) or 8<=y<8+thickness}
            yield shape(dots)
            yield shape((x0-1 if x==12 else x,y) for x,y in dots)


def main():
    records={}
    probes=list(rails())
    assert all(sum(a)==sum(b) and largest(a)[0]==largest(a)[1] and largest(b)[0]<largest(b)[1]
               for a,b in zip(probes[::2],probes[1::2]))
    for name in ("outline","join","tips","waves","late","piece"):
        counts=[]
        for seed in SEEDS:
            data=load(f"{name}-{seed}")
            t=data["test"]
            trials=data["school"]["trials"]
            def first(need):
                return min((n for trial in trials for n,(a,b) in enumerate(trial["rows"])
                            if a and (b or not need)),default=0)
            assert t["limit"]==first(True)
            assert t["moves"]==trials[t["k"]]["moves"][:t["limit"]]
            assert replay([dict(move=m) for m in t["moves"]],t["limit"])==t["paper"]
            if name in ("waves","late","piece"):
                prior=load(f"outline-{seed}")["school"]["trials"]
                assert [r["moves"] for r in trials]==[r["moves"] for r in prior]
            counts.append([first(False),t["limit"],largest(t["paper"]),
                           sum(v==1 for p in t["shuffles"] for v in p["close"])])
        eyes=lambda states:[dict(organ=escher.grow(escher.retina(s["seed"])),state=s) for s in states]
        job=dict(eyes=eyes(load("space-47")["audit"]),fine=eyes(data["fine"]),
                 goal=pictures()[1],saved=data["school"]["state"],
                 wide=name if name in ("waves","late","piece") else name!="outline",
                 probes=probes+[load("outline-47")["test"]["paper"]])
        out=run(sketch.grow(data["gene"]),[job],outline=True)[0]["probes"]
        scores=[sum(v==1 for r in out[i:24:2] for v in r["close"]) for i in [0,1]]
        print(name,counts,scores,out[-1]["close"],flush=True)
        records[name]=dict(counts=counts,railVotes=out[:24],old=out[-1])
    save(HOME/"rail-test.json",records)


if __name__=="__main__":
    main()
