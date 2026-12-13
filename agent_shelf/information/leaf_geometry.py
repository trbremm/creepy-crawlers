"""Direct small-cube search, independent of the three-variable cut scorer."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import log2


def classes(f,events,n):
    groups = defaultdict(int)
    for x in range(1<<n):
        answer = tuple((f>>e[x])&1 for e in events)
        groups[answer] |= 1<<x
    return tuple(sorted(groups.values()))


def linear(n):
    return {sum(((x&s).bit_count()%2)<<x for x in range(1<<n)):s
            for s in range(1,1<<n)}


def ranking(qualifying,n,leaves,full,parity,weights=None):
    # Count exact extensions of a first leaf by one more bit. When there
    # are four classes each side must contain exactly two entire classes.
    reach = Counter()
    common = 0
    for blocks,goals in qualifying.items():
        value = len(goals) if weights is None else sum(weights[g] for g in goals)
        if len(blocks)<=2:
            common += value
        elif len(blocks)==4:
            for a,b in combinations(blocks,2):
                if not (a|b)&1:
                    reach[a|b] += value
        else:
            for h in leaves:
                if all(sum(bool(side&b) for b in blocks)<=2 for side in (h,full^h)):
                    reach[h] += value
    best = max(reach.values(),default=0)
    top = [h for h in leaves if reach[h]==best]
    raw = [f for f,s in parity.items() if s.bit_count()==1]
    return dict(through=best+common,top_hex=[hex(h) for h in top],
                and_reach=reach[raw[0]&raw[1]]+common, or_reach=reach[raw[0]|raw[1]]+common,
                parity_reach={format(s,f"0{n}b"):reach[f]+common for f,s in parity.items()},
                all_winners_linear=set(top)<=set(parity))


def measures(n,mode):
    states = range(1<<n)
    masks = [0]+[1<<i for i in range(n)]
    action = {"flip":lambda x,m:x^m, "clear":lambda x,m:x&~m, "set":lambda x,m:x|m}[mode]
    events = [[action(x,m) for x in states] for m in masks]
    orbit = [[action(x,m) for x in states] for m in states]
    leaves = range(2,1<<(1<<n),2)
    full = leaves.stop-1
    parity = linear(n)
    spectrum = Counter()
    failures = []
    qualifying = defaultdict(list)
    repeated = defaultdict(list)
    for f in leaves:
        partition = classes(f,events,n)
        spectrum[len(partition)] += 1
        if len(partition)>4:
            continue
        qualifying[partition].append(f)
        extended = classes(f,orbit,n)
        if extended!=partition:
            failures.append(f)
        if len(extended)<=4:
            repeated[extended].append(f)

    goals = {g for group in qualifying.values() for g in group}
    data = dict(n=n,events=mode,classes=dict(sorted(spectrum.items())),goals=len(goals),
                **ranking(qualifying,n,leaves,full,parity))
    survivors = {f for fs in repeated.values() for f in fs}
    data.update(changed_partitions=len(failures),first_change=failures[:1],
                orbit_goals=len(survivors))
    if mode!="flip":
        data["repeated"] = ranking(repeated,n,leaves,full,parity)
        variable = defaultdict(list)
        weights = {}
        counts = Counter()
        for blocks,fs in qualifying.items():
            for f in fs:
                nonconstant = sum(len({(f>>event[x])&1 for x in states})==2 for event in events[1:])
                # Fixed-point weights avoid breaking ties by summation order.
                bits = []
                for event in events[1:]:
                    p = sum((f>>x)&1 for x in event)/len(states)
                    bits.append(-sum(v*log2(v) for v in (p,1-p) if v))
                weights[f] = round(10**9*sum(bits)/n)
                counts[nonconstant] += 1
                if nonconstant==n:
                    variable[blocks].append(f)
        weighted = ranking(qualifying,n,leaves,full,parity,weights)
        weighted["available_across_feasible"] = sum(weights.values())
        data["entropy_nano"] = weighted
        data["variable_counts"] = dict(sorted(counts.items()))
        data["no_constants"] = ranking(variable,n,leaves,full,parity)
    if mode=="flip":
        lines = sorted({tuple(sorted((a,b,a^b))) for a,b in combinations(parity,2)})
        # Compute incident goals by listing every binary predicate of each
        # plane, without testing their individual edit signatures.
        generated = set()
        incident = defaultdict(set)
        for a,b,c in lines:
            cuts = {a,b,c,a&b,a|b,a&~b,b&~a}
            generated.update(cuts)
            for h in (a,b,c):
                incident[h].update(cuts)
        data.update(lines=[[parity[x] for x in line] for line in lines],
                    generated=len(generated),same_goals=generated==goals==survivors,
                    same_reach=all(len(incident[f])==data["through"] for f in parity))
    return data


def run():
    return [measures(n,mode) for n in (3,4) for mode in ("flip","clear","set")]


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
