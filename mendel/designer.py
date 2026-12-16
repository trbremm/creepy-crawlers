"""Mendel's search grammar. No gene names a particular creature allele."""
from random import Random

DOMAINS=dict(structure=(0,1,2,3,4), leap=(0,1,2,3,4), patience=(1,2,5),
             risk=(0,.25,.5,.75,1), economy=(0,.01,.05,.15), explore=(0,1,2,3,4))


def validate(g):
    if (type(g) is not dict or set(g)!=set(DOMAINS) or
        any(not any(type(g[k]) is type(v) and g[k]==v for v in vv) for k,vv in DOMAINS.items())):
        raise ValueError("Invalid designer genome")
    return g


def birth(rng):
    return validate({k:rng.choice(v) for k,v in DOMAINS.items()})


def cross(a,b,rng):
    validate(a)
    validate(b)
    key=rng.choice(list(DOMAINS))
    child={k:rng.choice((a[k],b[k])) for k in DOMAINS}
    child[key]=rng.choice([v for v in DOMAINS[key] if v!=child[key]])
    return validate(child),key


def develop(g,shape,feedback,seed):
    """Expose just one tested phenotype per request to the designer."""
    validate(g)
    rng=Random(seed)
    cells=[(i,j) for i in range(shape[0]) for j in range(shape[1])]
    tested={}
    anchor=(0,0)
    for t in range(6):
        cell=anchor
        if t:
            if (t-1)%g["patience"]==0:
                anchor=min(tested,key=tested.get)
            axis=int(rng.randrange(4)<g["structure"])
            free=[p for p in cells if p not in tested]
            if rng.randrange(4)<g["explore"]:
                anchor=rng.choice(list(tested))
            if rng.randrange(4)>=g["leap"]:
                free=[p for p in free if p[1-axis]==anchor[1-axis]] or free
            cell=rng.choice(free)
        a,b,cost=feedback(cell)
        tested[cell]=(1-g["risk"])*a+g["risk"]*b+g["economy"]*cost
    return min(tested,key=tested.get),list(tested)

