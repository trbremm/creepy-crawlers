"""Run python -m agent_shelf.information.frontier. Bit x labels world x."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
import json

from .breadth import bit


def threshold_tables():
    # Integer witnesses for all signed two-input thresholds, including constants.
    return {sum(int(a*s+b*x >= c) << (2*s+x) for s,x in product(range(2),repeat=2))
            for a,b,c in product(range(-2,3),repeat=3)}


OLD = threshold_tables()


def step(g, state, x):
    return bit(g,2*state+x)


def closure():
    # Extra slots can reread x but have no scratch or copy of the old state.
    have = {12}
    while True:
        new = {sum(step(g,bit(h,i),i%2)<<i for i in range(4))
               for h in have for g in OLD}
        if new <= have:
            return sorted(have)
        have |= new


def run(program, word):
    state = word[0]
    for g,x in zip(program,word[1:],strict=True):
        state = step(g,state,x)
    return state


def circuits(n):
    best = {}
    words = list(product(range(2),repeat=n))
    for gates in product(range(16),repeat=n-1):
        f = sum(run(gates,w)<<i for i,w in enumerate(words))
        if f and not f&1:
            candidate = (sum(g not in OLD for g in gates),gates)
            best[f] = min(best.get(f,candidate),candidate)
    return best


def width(f,n):
    # Prefix fixes a contiguous block of suffix answers, MSB first.
    return max(len({(f>>i)&((1<<size)-1) for i in range(0,1<<n,size)})
               for size in (1<<k for k in range(1,n)))


@lru_cache(None)
def cube(n):
    points = range(1<<n)
    axes = [1<<i for i in reversed(range(n))]
    edges = [(x,x^a) for x in points for a in axes if not x&a]
    faces = [(a,b,x,x^a,x^b,x^a^b) for a,b in combinations(axes,2)
             for x in points if not x&(a|b)]
    return edges,faces


def geometry(f,n):
    edges,faces = cube(n)
    boundary = sum(bit(f,x)^bit(f,y) for x,y in edges)
    alternating = [(a,b) for a,b,x,y,z,w in faces
                   if bit(f,x)==bit(f,w)!=bit(f,y)==bit(f,z)]
    return boundary,len(alternating),len({b for a,b in alternating})


def classes(n):
    # Reindex the entire fixed-order search, including ignored coordinates.
    ordered = circuits(n)
    routes = defaultdict(list)
    for order in permutations(range(n)):
        ids = [sum(w[j]<<(n-1-i) for i,j in enumerate(order))
               for w in product(range(2),repeat=n)]
        for f,(price,_) in ordered.items():
            task = sum(bit(f,j)<<x for x,j in enumerate(ids))
            routes[task].append((price,order))
    return ordered,routes


def diagnose(f,n):
    """For a small complete truth table, find a route without enumerating gates."""
    if not 0 <= f < 1<<(1<<n) or n<2:
        raise ValueError("Supply a truth table on at least two inputs")
    best_width = 1<<n
    for p in permutations(range(n)):
        # p gives the arrival order of the original input coordinates.
        table = 0
        for x,w in enumerate(product(range(2),repeat=n)):
            original = sum(w[i]<<(n-1-j) for i,j in enumerate(p))
            table |= bit(f,original)<<x
        needed = width(table,n)
        best_width = min(best_width,needed)
        if needed<=2:
            _,faces,calls = geometry(table,n)
            return dict(order=p,faces=faces,xor_calls=calls)
    return dict(order=None,min_prefix_classes=best_width)


def count_at_gap(n):
    ordered,routes = classes(n)
    buckets = defaultdict(Counter)
    examples = {}
    diagnostics = Counter()
    costs = Counter()
    for f in range(2,1<<(1<<n),2):
        boundary,faces,marked = geometry(f,n)
        fits = width(f,n)<=2
        fixed = ordered[f][0] if f in ordered else None
        best = min(routes[f])[0] if f in routes else None
        label = "memory" if best is None else ("new" if best else "old")
        buckets[boundary][label] += 1
        examples.setdefault((boundary,label),f)
        costs["infeasible" if best is None else str(best)] += 1
        diagnostics["width_errors"] += fits != (fixed is not None)
        diagnostics["price_errors"] += fits and marked != fixed
        diagnostics["face_false_positive"] += bool(faces) and label!="new"
        diagnostics["face_false_negative"] += not faces and label=="new"
        diagnostics["routing_rescues"] += fixed is None and best is not None
        diagnostics["routing_to_old"] += fixed is None and best==0
        diagnostics["cheaper_order"] += fixed is not None and best<fixed
        diagnostics["mixed_prices"] += f in routes and len({v for v,_ in routes[f]})>1
    # Best one-sided cutoff, chosen with hindsight across all tasks.
    cutoffs = [(sum(row["old"]+row["memory"] if k>=t else row["new"]
                    for k,row in buckets.items()),t) for t in range(n*2**(n-1)+2)]
    return dict(total=sum(costs.values()),fixed=Counter(k for k,_ in ordered.values()),
                all_orders=costs,boundary=buckets,diagnostics=diagnostics,
                best_boundary_errors_and_cutoff=min(cutoffs),
                examples={f"{k}-{label}":v for (k,label),v in examples.items()})


def report():
    return dict(threshold=sorted(OLD),reread=closure(),
                sizes={str(n):count_at_gap(n) for n in (3,4)})


if __name__=="__main__":
    print(json.dumps(report(),indent=2))
