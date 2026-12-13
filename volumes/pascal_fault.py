"""Transport the frozen contact score through four linear stages with one midpoint fault."""
from .pascal_bank import ROOT, np, argparse, json
from .pascal_widths import dataset, support, TICKS, DELAY

PAD, N = 4, 26
AXIS = np.arange(N)-PAD
ARMS = ("straight","pascal","off","early","late","copies","pairs")


def source(fresh=False):
    prior = json.loads((ROOT/"results/pascal_widths.json").read_text())
    x, cases = dataset(701,(.07,.1,.155,.275,.4,.58),(8,19,29,42,56)) if fresh else dataset()
    if not fresh:
        assert prior["cases"] == cases
    frozen = prior["arms"]["active2"]
    raw = support(x,2)
    stable = np.minimum.reduce([np.pad(raw,((t,0),(0,0),(0,0)))[:TICKS] for t in range(4)])
    mass = stable.max(axis=2)
    tied = stable==mass[:,:,None]
    # Resolve ties on the closest strongest site to the tied mean.
    midpoint = (tied @ np.arange(17))/tied.sum(axis=2)
    address = np.argmin(np.where(tied,abs(np.arange(17)-midpoint[:,:,None]),np.inf),axis=2)
    mass = np.pad(mass,((DELAY,0),(0,0)))[:TICKS]
    address = np.pad(address,((DELAY,0),(0,0)))[:TICKS]
    if not fresh and not np.array_equal(mass,np.array(frozen["scores"])):
        raise ValueError("Frozen score changed")
    return mass,address,cases,frozen


def routing(name):
    identity = np.eye(N)
    def step(d):
        return np.eye(N,k=d)
    half = [(identity+step(d))/2 for d in (1,-1,1,-1)]
    binomial = sum(w*step(i-2) for i,w in enumerate((1,4,6,4,1)))/16
    if name=="pascal":
        return half
    if name=="off":
        return [(identity+identity)/2 for _ in half]
    if name=="pairs":
        return [(identity+identity[np.arange(N)^1])/2]*4
    stages = [identity]*4
    if name in ("early","late"):
        stages[0 if name=="early" else 2] = binomial
    elif name=="copies":
        stages[0] = (step(-1)+step(1))/2
    elif name!="straight":
        raise ValueError(name)
    return stages


def lookup(name):
    a,b,c,d = routing(name)
    first,last = a@b,c@d
    table = []
    for broken in [*range(N),None]:
        y = first.copy()
        if broken is not None:
            y[:,broken] = 0
        table.append(y@last)
    table = np.array(table)
    mass = table.sum(axis=2)
    center = (table@AXIS)/np.where(mass==0,1,mass)
    return mass,center


def decode(name, mass, address, broken, h):
    weights,centers = lookup(name)
    strength = weights[broken,address+PAD]*mass
    active = strength>h
    t = np.where(active.any(axis=0),active.argmax(axis=0),TICKS)
    locations = centers[broken,address[np.minimum(t,TICKS-1),np.arange(len(t))]+PAD]
    return t,np.where(t<TICKS,locations,-1.),strength


def run():
    mass,address,cases,frozen = source()
    h = frozen["threshold"]
    old,loc,_ = decode("straight",mass,address,N,h)
    assert old.tolist()==frozen["alarms"]
    centers = np.array([c["center"] for c in cases])
    starts = np.array([c["start"] for c in cases])
    patch = np.array([c["kind"]=="patch" for c in cases])
    target = np.where(old<TICKS,loc,centers).astype(int)+PAD
    def hits(t):
        return patch & (t>=starts+7) & (t<starts+16)
    ok = hits(old)
    col = np.arange(len(cases))
    result = dict(cases=cases,threshold=h,old=old.tolist(),location=loc.tolist(),arms={})
    for offset in (None,0,-1,1,-2,2):
        broken = N if offset is None else target+offset
        straight,straight_loc,base = decode("straight",mass,address,broken,h)
        groups = {}
        for name in ARMS:
            t,x,strength = decode(name,mass,address,broken,h)
            if name=="off" and not np.array_equal(strength,base):
                raise ValueError("Rollback failed")
            if offset is None and name!="pairs":
                assert np.array_equal(t,old) and np.allclose(x,loc)
            lost = ok & ~hits(t)
            changed = (t!=straight)|(abs(x-straight_loc)>1e-10)
            first = min(np.flatnonzero(changed),key=lambda i:min(t[i],straight[i]),default=None)
            kept = hits(t)
            retained = strength[old[ok],col[ok]]/mass[old[ok],col[ok]]
            stats = dict(hits=int(kept.sum()),lost=int(lost.sum()),
                         rescues=int((kept & ~hits(straight)).sum()),
                         harms=int((~kept & hits(straight)).sum()),
                         false=int(((t<TICKS)&~patch).sum()),changed=int(changed.sum()),
                         preserved=int(((t==old)&(abs(x-loc)<1e-10)&ok).sum()),
                         delayed=int((kept & ok & (t>old)).sum()),
                         retained=float(retained.mean()),
                         mae=float(np.mean(abs(x[kept]-centers[kept]))) if kept.any() else None,
                         first=int(first) if first is not None else None)
            groups[name] = dict(stats=stats,t=t.tolist(),x=x.tolist())
            if name!="off":
                print(offset,name,*(stats[k] for k in ("hits","rescues","harms","preserved","delayed","false","retained","mae","first")))
        result["arms"][str(offset)] = groups
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run()
    if args.out:
        with open(args.out,"x",encoding="utf-8") as file:
            json.dump(data,file,allow_nan=False)
