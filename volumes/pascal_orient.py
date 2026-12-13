"""Fresh exhaustive single-lane faults and a hypothetical orienting choice."""
from .pascal_fault import source, ARMS, N, PAD, lookup, decode, np, argparse, json


def verify_transport(name):
    # Independent midpoint distributions. Downstream symmetric spreading preserves
    # total mass and first moment, including when one midpoint site goes quiet.
    weights,locations = lookup(name)
    for x in range(17):
        paths = {"straight":{0:1}, "off":{0:1}, "late":{0:1},
                 "early":dict(zip(range(-2,3),[1/16,4/16,6/16,4/16,1/16])),
                 "copies":{-1:.5,1:.5},"pascal":{-1:.25,0:.5,1:.25},
                 "pairs":{0:.5,(-1 if x%2 else 1):.5}}[name]
        for broken in range(N+1):
            survivors = [(x+dx,w) for dx,w in paths.items() if x+dx+PAD!=broken]
            mass = sum(w for _,w in survivors)
            assert mass == weights[broken,x+PAD]
            if mass:
                centroid = sum(i*w for i,w in survivors)/mass
                if name=="pairs":
                    centroid = x-x%2+.5
                assert abs(centroid-locations[broken,x+PAD]) < 1e-12


def direction(x):
    return np.sign(np.floor(x+.5)-8).astype(int)


def run():
    mass, address, cases, frozen = source(fresh=True)
    threshold = frozen["threshold"]
    orig_t,orig_x,_ = decode("straight",mass,address,N,threshold)
    target = direction(np.array([r["center"] for r in cases]))
    patch = np.array([r["kind"]=="patch" for r in cases])
    onset = np.array([r["start"] for r in cases])
    def measure(t,x):
        hit = patch & (onset+7<=t) & (t<onset+16)
        return hit, hit & (direction(x)==target)
    orig_hit,orig_ok = measure(orig_t,orig_x)
    result = dict(cases=cases,threshold=threshold,arms={})
    for name in ARMS:
        verify_transport(name)
        rows = []
        for broken in [None,*range(2,15)]:
            fault = N if broken is None else broken+PAD
            st,sx,straight = decode("straight",mass,address,fault,threshold)
            t,x,y = decode(name,mass,address,fault,threshold)
            if name=="off":
                assert np.array_equal(y,straight)
            if broken is None and name!="pairs":
                assert np.array_equal(t,orig_t) and np.allclose(x,orig_x)
            hit, good = measure(t,x)
            base_hit, base_ok = measure(st,sx)
            diff = (t!=st)|((t<80)&(direction(x)!=direction(sx)))
            first = min(np.flatnonzero(diff),key=lambda i:min(t[i],st[i]),default=None)
            masks = dict(hit=hit,correct=good,lost=orig_hit&~hit,rescue=hit&~base_hit,
                         harm=base_hit&~hit,lost_action=orig_ok&~good,
                         action_rescue=good&~base_ok,action_harm=base_ok&~good,
                         changed=diff,false=(t<80)&~patch,
                         preserved=orig_hit&(t==orig_t)&(abs(x-orig_x)<1e-10))
            counts = {k:int(v.sum()) for k,v in masks.items()}
            rows.append(dict(broken=broken,counts=counts,t=t.tolist(),x=x.tolist(),
                             first=int(first) if first is not None else None))
        summary = {k:sum(row["counts"][k] for row in rows[1:]) for k in counts}
        print(name,rows[0]["counts"]["hit"],rows[0]["counts"]["correct"],summary)
        result["arms"][name] = dict(rows=rows,summary=summary)
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    result = run()
    if args.out:
        with open(args.out,"x",encoding="utf-8") as f:
            json.dump(result,f,allow_nan=False)
