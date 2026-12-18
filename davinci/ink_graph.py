"""Graph analysis on undirected chains of two-lane cycles."""
from math import hypot
from mendel.artist_pair import render


def anatomy(edges,pin,finish):
    adj={}
    for i,j in edges:
        if i==j or j in adj.get(i,set()):
            raise ValueError("not a simple graph")
        adj.setdefault(i,set()).add(j)
        adj.setdefault(j,set()).add(i)
    if any(len(v) not in (2,4) for v in adj.values()) or pin==finish:
        raise ValueError("expected a chain of cycles")
    layers=[]
    used=set()
    node=pin
    while node!=finish:
        lanes=[]
        for nxt in sorted(adj[node]-used):
            path=[node,nxt]
            while len(adj[path[-1]])==2 and path[-1]!=finish:
                step,=adj[path[-1]]-{path[-2]}
                if step in path:
                    raise ValueError("unclosed layer")
                path.append(step)
            lanes.append(path)
        if len(lanes)!=2 or lanes[0][-1]!=lanes[1][-1] or any(len(p)<3 for p in lanes):
            raise ValueError("expected two subdivided routes to one joint")
        if any(v in used for p in lanes for v in p):
            raise ValueError("loop in contracted graph")
        used.update(v for p in lanes for v in p[:-1])
        layers.append(lanes)
        node=lanes[0][-1]
    if used|{finish}!=set(adj) or sum(len(p)-1 for layer in layers for p in layer)!=len(edges):
        raise ValueError("unused ink")
    return layers


def shutters(layers):
    # Return addresses only. The graph reader never receives timestamps.
    return [[p[-2] for p in left]+[p[1] for p in right]
            for left,right in zip(layers,layers[1:])]


def smooth(layers,xy):
    # Additive turn cost separates over junctions since both lanes are used.
    def cost(u,v,w):
        a,b=[(xy[j][0]-xy[i][0],xy[j][1]-xy[i][1]) for i,j in [(u,v),(v,w)]]
        return 1-(a[0]*b[0]+a[1]*b[1])/(hypot(*a)*hypot(*b))
    return [min((0,1),key=lambda flip:sum(cost(p[-2],p[-1],right[i^flip][1])
            for i,p in enumerate(left))) for left,right in zip(layers,layers[1:])]


def route(layers,start,flips):
    if len(flips)!=len(layers)-1:
        raise ValueError("missing junction")
    lane,=[i for i,p in enumerate(layers[0]) if p[1]==start]
    path=[]
    for layer,flip in zip(layers,[0]+list(flips),strict=True):
        if flip is None:
            return None
        lane^=flip
        path.extend(layer[lane][1:-1])
    return path


def genome(layers,start,flips,**gains):
    ids=route(layers,start,flips)
    return render(ids,**gains) if ids else None


def audit(flips,observe):
    """Check graph parity against fresh distant comparisons.

    Assumptions: at most one bad local pairing and reliable spare sensors.
    The observer returns an order bit comparing lane zero to lane k.
    """
    prefix=[0]
    for f in flips:
        if f is None:
            raise ValueError("unresolved junction")
        prefix.append(prefix[-1]^f)
    checks=[]
    def mismatch(k):
        reading=observe(k)
        checks.append([k,reading])
        if reading is None:
            raise ValueError("no independent contrast")
        return prefix[k]!=reading
    lo,hi=0,len(flips)
    fixed=list(flips)
    if mismatch(hi):
        while hi-lo>1:
            mid=(lo+hi)//2
            if mismatch(mid):
                hi=mid
            else:
                lo=mid
        fixed[lo]^=1
        return fixed,lo,checks
    return fixed,None,checks
