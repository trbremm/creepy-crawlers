"""Matched replay on whole lives. Metrics stay outside the tissue."""
import gzip
import json
import random
import sys
import numpy as np
from mendel import horizon_transfer as genes
from volumes.horizon_transfer import Window
from volumes.oriented import episode
from .horizon_transfer import HOME, read, save, select

DEV = (11,29,47)
FRESH = tuple(range(613,625))
PRIMARY = [(i,) for i in range(5)]
PAIR = [(1,4)]


def episodes(board, frames):
    data = [episode(board,y,x["roots"][1]) for x,y in zip(frames,frames[1:])]
    assert len(data) == 18
    return data


def write(board, data, swap=False, shift=0, straight=False):
    net = Window(board)
    for i,(h,m,p) in enumerate(data):
        q = data[(i+shift)%len(data)][2]
        faces = [[a[0],b[1]] for a,b in zip(q,p)]
        net.write(h,m,[x[::-1] for x in faces] if swap else faces,
                  [1,1] if straight else None)
    copy = Window(board)
    copy.rest[:] = net.rest
    return copy


def query(net, data, mask=(), sign=1, shift=0):
    out = []
    for i,(_,actions,_) in enumerate(data[:-3]):
        h = np.array(data[(i+shift)%15][0])
        if mask:
            before = np.arcsinh(h/net.s["width"])
            h[list(mask)] = 0
            changed = np.flatnonzero(np.any(before != np.arcsinh(h/net.s["width"]),axis=1))
            assert tuple(changed) == mask
        out.append([net.recall(h,u,sign) for u in actions])
    return np.array(out)


def targets(data):
    return np.array([p for h,a,p in data[:-3]])


def score(y,t):
    margin = np.sum((y[...,0,:]-y[...,1,:])*(t[...,0,:]-t[...,1,:]),axis=-1)
    err = np.sum((y-t)**2,axis=-1)
    other = np.sum((y[...,0,:]-t[:,::-1,0,:])**2,axis=-1)
    return dict(n=margin.size, correct=int((margin>1e-12).sum()),
                ties=int((abs(margin)<=1e-12).sum()),
                nearer=int((other-err[...,0]>1e-12).sum()),
                rms=np.sqrt(err.reshape(-1,2).mean(axis=0)).tolist())


def pool(rows):
    n = sum(r["n"] for r in rows)
    return dict(**{k:sum(r[k] for r in rows) for k in ("n","correct","ties","nearer")},
                rms=np.sqrt(sum(np.square(r["rms"])*r["n"] for r in rows)/n).tolist())


def assay(board,data,masks):
    net = write(board,data)
    def test(mask):
        return score(query(net,data,mask),targets(data))
    return dict(full=test(()), partial=pool([test(m) for m in masks]))


def protect(first, best, score):
    a,b = first["full"], score["full"]
    reasons = [k for k in ("correct","nearer") if (a[k]-b[k])*90 > 2*a["n"]]
    return reasons + [k for k,x,y in zip(("imagined","felt"),a["rms"],b["rms"]) if y>1.1*x]


def develop(verify):
    fine = HOME / "fine"
    founder = genes.edit(read(fine / "genome.json"))
    board = genes.grow(founder)
    lives = {}
    for seed in DEV:
        with gzip.open(fine / f"{seed}.json.gz") as f:
            record = json.load(f)
        data = lives[seed] = episodes(board,record["events"])
        np.testing.assert_array_equal(write(board,data).rest,record["present"]["tissue"]["rest"])

    def measure(card):
        sibling = genes.grow(card)
        runs = {str(s):assay(sibling,d,[(5,)]) for s,d in lives.items()}
        return dict(lives=runs, **{k:pool([r[k] for r in runs.values()]) for k in ("full","partial")})

    def search(rounds):
        return select(founder, rounds, measure, protect,
                      lambda s:(-s["partial"]["correct"],sum(s["full"]["rms"])),
                      lambda c:dict(contacts=1024, rest=2*1024*48, inputs=1024*(2*c["window"]+2)),
                      "delayed imagined and felt acceleration",
                      "fine/genome.json, fixed fine lives, gates in PREDICTION.md")

    staged, a = search([("material",genes.material),("structure",genes.structure)])
    grid = genes.grid(founder)
    random.Random(213).shuffle(grid)
    flat, b = search([("flat",lambda _:grid[:7])])
    assert [a["rows"][0]["score"][k]["correct"] for k in ("full","partial")] == [90,54]
    save("memory",dict(staged=a,flat=b),verify)
    save("freeze",dict(staged=staged,flat=flat, fine=founder, broad=genes.material(founder)[0],
                       material=next((genes.edit(founder["parent"],**r["recipe"]) for r in a["rows"]
                                      if r["stage"]=="material" and r["decision"]=="retained"),founder),
                       flat4=select_prefix(founder,b), rules=(HOME/"transfer/PREDICTION.md").read_text(),
                       seeds=list(FRESH), primary=[list(m) for m in PRIMARY], challenge=[[1,4]]),verify)


def select_prefix(founder, ledger):
    rows = [r for r in ledger["rows"][1:5] if r["decision"] in ("outranked","retained")]
    if not rows:
        return founder
    best = min(rows,key=lambda r:(-r["score"]["partial"]["correct"],sum(r["score"]["full"]["rms"])))
    return genes.edit(founder["parent"],**best["recipe"])


if __name__ == "__main__":
    develop("--verify" in sys.argv)
