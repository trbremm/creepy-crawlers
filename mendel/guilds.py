"""Two independent Mendel grammars. Neither can name a brain allele."""
from random import Random

DOMAINS={
    "explorer":dict(structure=range(5), leap=range(5), patience=(1,2,5),
                    explore=range(5), coverage=range(5)),
    "judge":dict(risk=range(5), economy=(0,1,5,15), worst=range(5))
}
FLAT=dict(structure=2,leap=4,patience=1,explore=0,coverage=0)
EVEN=dict(risk=2,economy=0,worst=0)


def validate(role,g):
    domain=DOMAINS[role]
    if (type(g) is not dict or set(g)!=set(domain) or
            any(type(g[k]) is not int or g[k] not in choices for k,choices in domain.items())):
        raise ValueError(role)
    return g


def birth(role,rng):
    return validate(role,{k:rng.choice(v) for k,v in DOMAINS[role].items()})


def cross(role,a,b,rng):
    domain=DOMAINS[role]
    child={k:rng.choice([a[k],b[k]]) for k in domain}
    k=rng.choice(list(domain))
    child[k]=rng.choice([x for x in domain[k] if x!=child[k]])
    return validate(role,child),k


def propose(g,design,seed,geometry=None):
    validate("explorer",g)
    rng=Random(seed)
    cells=[(i,j) for i in range(len(design)) for j in range(len(design[0]))]
    anchor=(0,0)
    tried=[anchor]
    for t in range(5):
        if t%g["patience"]==0:
            anchor=min(tried,key=lambda p:sum(design[p][:2]))
        if rng.randrange(4)<g["explore"]:
            anchor=rng.choice(tried)
        axis=int(rng.randrange(4)<g["structure"])
        free=[p for p in cells if p not in tried]
        if rng.randrange(4)>=g["leap"]:
            free=[p for p in free if p[1-axis]==anchor[1-axis]] or free
        if rng.randrange(4)<g["coverage"]:
            def overlap(p):
                return sum((p[0]==q[0])+(p[1]==q[1]) for q in tried)
            least=min(map(overlap,free))
            free=[p for p in free if overlap(p)==least]
        pick=rng.choice(free)
        tried.append(pick if geometry is None else geometry(free,pick,t))
    return tried


def choose(g,feedback):
    validate("judge",g)
    def score(i):
        a,b,cost=feedback[i]
        average=((4-g["risk"])*a+g["risk"]*b)/4
        return average+(max(a,b)-average)*g["worst"]/4+cost*g["economy"]/100
    return min(range(len(feedback)),key=score)
