"""Exhaustive two-bit experiment. Run python -m agent_shelf.information.breadth."""
from collections import Counter, defaultdict
from itertools import combinations, permutations
import json
from math import log2

WORLDS = range(8)
PAIRS = list(combinations(WORLDS, 2))
# Bit i is the output on world i, with binary digits L,M,B from high to low.
L, M, B = 240, 204, 170
V = L | M
D, P = L & ~B, V & ~B
FAMILY = {"see":L, "remember":V, "pause":D, "both":P}
EDITS = {"now":(0,), "once":(0,4,2,1), "any":tuple(WORLDS)}
CUTS = range(2,256,2)  # pin output at 000 to zero, identifying complements
NAMES = {L:"L", M:"M", B:"B", V:"L|M", D:"L&~B", P:"(L|M)&~B",
         L^M:"L^M", L^B:"L^B", M^B:"M^B"}


def name(f):
    return NAMES.get(f, format(f,"08b")[::-1])


def bit(f,x):
    return (f>>x)&1


def distinctions(values):
    return sum(1<<j for j,(a,b) in enumerate(PAIRS) if values[a]!=values[b])


def signature(f,edits):
    return [tuple(bit(f,x^e) for e in edits) for x in WORLDS]


def entropy(xs):
    return sum(n/8*log2(8/n) for n in Counter(xs).values())


def mutual(f,targets):
    values = [bit(f,x) for x in WORLDS]
    return entropy(values)+entropy(targets)-entropy(list(zip(values,targets)))


def requirement(f,edits):
    return distinctions(signature(f,edits))


def encoder(a,b):
    return [2*bit(a,x)+bit(b,x) for x in WORLDS]


def decode(code,f,edits):
    """Independent constructive check. A missing code is a don't-care."""
    tables = []
    for e in edits:
        table = [None]*4
        for x,m in enumerate(code):
            y = bit(f,x^e)
            if table[m] not in (None,y):
                return None
            table[m] = y
        tables.append(table)
    return tables


def gate_cost(table):
    # A complemented wire or constant is free. Any remaining map costs one LUT.
    free = (0,15,12,3,10,5)
    return int(not any(all(v is None or bit(w,i)==v for i,v in enumerate(table)) for w in free))


def formulas():
    """Minimum binary LUT count for a formula tree with complemented wires."""
    cost = {L:0,M:0,B:0}
    expr = {f:name(f) for f in cost}
    size = 0
    while len(cost)<len(CUTS):
        size += 1
        before = len(cost)
        for a,b in combinations(list(cost),2):
            if cost[a]+cost[b]+1!=size:
                continue
            # All essential binary operations up to output complement.
            u,v = expr[a],expr[b]
            for f,t in ((a&b,f"({u}&{v})"),(a|b,f"({u}|{v})"),
                        (a&~b,f"({u}&~{v})"),(b&~a,f"({v}&~{u})"),(a^b,f"({u}^{v})")):
                if f and f not in cost:
                    cost[f],expr[f] = size,t
        if len(cost)==before and size>2*max(cost.values())+1:
            raise RuntimeError("Incomplete basis")
    return cost,expr


def up(z,needs):
    """Incidence zeta at a partition z. Each satisfied goal counts once."""
    return tuple(k for k,r in needs.items() if z&r==r)


def can_extend(f,rows):
    # Each side of the first cut has room for two more answer signatures.
    return all(len({rows[x] for x in WORLDS if bit(f,x)==side})<=2 for side in (0,1))


def best(scores):
    top = max(scores.values())
    return dict(score=top,leaves=[name(f) for f,v in scores.items() if v==top])


def summarize(edits,cost,parts):
    rows = {k:signature(f,edits) for k,f in FAMILY.items()}
    needs = {k:distinctions(v) for k,v in rows.items()}
    flexible = {f:set() for f in CUTS}
    fixed = defaultdict(list)
    for z,bases in parts.items():
        covered = up(z,needs)
        fixed[covered].append(z)
        for a,b in bases:
            flexible[a].update(covered)
            flexible[b].update(covered)
    for f in CUTS:
        if flexible[f]!={k for k,v in rows.items() if can_extend(f,v)}:
            raise AssertionError(name(f))
    maximum = max(map(len,fixed))
    winners = []
    for keys,zs in fixed.items():
        if len(keys)!=maximum:
            continue
        for z in zs:
            choices = []
            for a,b in parts[z]:
                code = encoder(a,b)
                tables = [t for k in keys for t in decode(code,FAMILY[k],edits)]
                choices.append(dict(leaves=[name(a),name(b)],encoder_gates=cost[a]+cost[b],
                                    decoder_gates=sum(map(gate_cost,tables)),entropy=entropy(code)))
            winners.append(dict(goals=list(keys),bases=choices))
    signals = {f:round(sum(mutual(f,t) for t in rows.values())/len(rows),10) for f in CUTS}
    all_rows = [signature(f,edits) for f in CUTS]
    universal = {f:sum(can_extend(f,t) for t in all_rows) for f in CUTS}
    return dict(classes={k:len(set(v)) for k,v in rows.items()},
                joint_classes=len(set(zip(*rows.values()))),
                fixed_histogram={str(n):sum(len(v) for k,v in fixed.items() if len(k)==n)
                                 for n in range(maximum+1)},
                winners=winners, first=best({f:len(v) for f,v in flexible.items()}),
                information=best(signals), all_goals=best(universal),
                raw_first={name(f):dict(feasible=sorted(flexible[f]),information=signals[f],
                                       all_goals=universal[f]) for f in (L,M,B,V,D,P)},
                blocking_only=best({f:len(v & {"pause","both"}) for f,v in flexible.items()}))


def partitions():
    cuts = {f:requirement(f,(0,)) for f in CUTS}
    parts = defaultdict(list)
    for a,b in combinations(CUTS,2):
        parts[cuts[a]|cuts[b]].append((a,b))
    return parts


def stable(code,events):
    # Can the compressed state be updated deterministically after every event?
    return all(len({code[event(x)] for x in WORLDS if code[x]==m})==1
               for event in events for m in set(code))


def toggle_graph(code):
    return [[sum(code[x]==i and code[x^e]==j for x in WORLDS for e in (4,2,1))
             for j in range(4)] for i in range(4)]


def effort(parts,cost):
    """The first leaf is installed before the goal. Budget includes partner."""
    report = {}
    for kind in ("flip","clear","set"):
        events = {"flip":lambda x,m:x^m, "clear":lambda x,m:x&~m,
                  "set":lambda x,m:x|m}
        needs = {f:distinctions([tuple(bit(f,events[kind](x,e)) for e in EDITS["once"])
                                 for x in WORLDS]) for f in CUTS}
        # Transpose coverage back onto the design choices, counting a goal once.
        budgets = (0,1,2,8)
        reached = {limit:defaultdict(set) for limit in budgets}
        for z,bases in parts.items():
            covered = up(z,needs)
            for a,b in bases:
                for limit in budgets:
                    if cost[a]+cost[b]<=limit:
                        reached[limit][a].update(covered)
                        reached[limit][b].update(covered)
        report[kind] = {str(limit):best({f:len(v) for f,v in group.items()})
                        for limit,group in reached.items()}
    return report


def first_across_roles():
    results = {}
    for light,memory,block in permutations((L,M,B)):
        policies = (light,light|memory,light&~block,(light|memory)&~block)
        rows = [signature(f,EDITS["once"]) for f in policies]
        results[name(light)+name(memory)+name(block)] = best({
            f:sum(can_extend(f,t) for t in rows) for f in CUTS})
    return results


def scene(start):
    """An obstruction hides the light, then clears. Memory stays available if set."""
    behind = (start|1)&3
    return [dict(world=format(x,"03b"),answers={k:bit(f,x) for k,f in FAMILY.items()})
            for x in (start,behind,behind&6)]


def run():
    parts = partitions()
    costs,expr = formulas()
    edits = EDITS["once"]
    needs = {k:requirement(f,edits) for k,f in FAMILY.items()}
    raw = {}
    toggles = [lambda x,e=e:x^e for e in edits]
    occlude = lambda x:x&3 if x&1 else x
    for a,b in combinations((L,M,B),2):
        code = encoder(a,b)
        raw[name(a)+name(b)] = dict(entropy=entropy(code),graph=toggle_graph(code),
            coverage=up(distinctions(code),needs),occlusion_update=stable(code,[occlude]))
    counts = Counter(len(bases) for bases in parts.values())
    return dict(pair_count=sum(map(len,parts.values())),partitions=len(parts),
        factorizations={str(k):v for k,v in sorted(counts.items())},
        tree_costs={str(k):v for k,v in sorted(Counter(costs.values()).items())},
        update_closed=sum(stable(encoder(*bases[0]),toggles) for bases in parts.values()),
        formulas={name(f):expr[f] for f in CUTS},
        raw=raw, roles=first_across_roles(), effort=effort(parts,costs),
        stories=[scene(4),scene(6)], horizons={k:summarize(e,costs,parts) for k,e in EDITS.items()})


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
