"""A finite exchange universe. Run --audit for all pairings, or --world 0 to inspect one."""
import argparse
from collections import Counter, defaultdict, deque
from itertools import combinations
from functools import cache
from random import Random


def matchings(nodes):
    if not nodes:
        yield ()
        return
    a, *rest = nodes
    for b in rest:
        if a//2 != b//2:
            for tail in matchings([x for x in rest if x != b]):
                yield ((a,b),) + tail


BASE = ((0,1),(2,3),(4,5),(6,7))
WORLDS = [BASE + pairs for pairs in matchings(range(8))]
PAIRS = list(combinations(range(8), 2))


def grow(contacts, seed, swap=None):
    # First eight exchanges form the common past for the future-contact intervention.
    parents = {i: () for i in range(8)}
    parents.update({8+i: pair for i,pair in enumerate(contacts)})
    pending = []
    children = defaultdict(list)

    def publish(event, depth):
        if depth == 8:  # stop recording, never used to choose partners
            return
        for parent in parents[event]:
            for sibling in children[parent]:
                pending.append((event, sibling, depth+1))
            children[parent].append(event)

    for e in range(8,16):
        publish(e,1)
    if swap:
        a,b = swap
        reroute = {8+a:8+b, 8+b:8+a}
        pending = [(reroute.get(x,x),reroute.get(y,y),d) for x,y,d in pending]
    rng = Random(seed)
    while pending:
        x,y,d = pending.pop(rng.randrange(len(pending)))
        e = len(parents)
        parents[e] = (x,y)
        publish(e,d)
    # Opaque names. Strip both queue order and the stopping counter.
    ids = rng.sample(range(10000), len(parents))
    return {ids[e]: tuple(ids[p] for p in parents[e]) for e in rng.sample(list(parents),len(parents))}, ids


def observe(graph):
    @cache
    def depth(e):
        return 1 + max((depth(p) for p in graph[e]), default=-1)

    layer = defaultdict(list)
    for e in graph:
        layer[depth(e)].append(e)
    first = layer[1]
    near = defaultdict(set)
    for u,v in combinations(first,2):
        if set(graph[u]).intersection(graph[v]):
            near[u].add(v)
            near[v].add(u)
    distances = {}
    for u in first:
        queue = deque([(u,0)])
        while queue:
            v,d = queue.popleft()
            if (u,v) in distances:
                continue
            distances[u,v] = d
            queue.extend((w,d+1) for w in near[v])
    # Masks propagate eight separate one-bit interventions in parallel.
    reach, effect, past, meetings = {}, {}, {}, {}
    for d in sorted(layer):
        for i,e in enumerate(layer[d]):
            if not d:
                reach[e] = effect[e] = 1 << i
                continue
            a,b = graph[e]
            reach[e] = reach[a] | reach[b]
            effect[e] = effect[a] ^ effect[b]
            past[e] = {e} if d == 1 else past[a] | past[b]
            for u,v in combinations(past[e],2):
                meetings.setdefault(frozenset((u,v)),d-1)
    profile = tuple((sum(reach[e].bit_count() for e in layer[d]),
                     sum(effect[e].bit_count() for e in layer[d])) for d in sorted(layer))
    return distances, meetings, profile, depth


def trial(contacts, seed, swap=None):
    graph, ids = grow(contacts,seed,swap)
    distances, meetings, profile, depth = observe(graph)
    ports = ids[8:16]
    pairs = [(ports[i],ports[j]) for i,j in PAIRS]
    prediction = tuple(distances.get(pair) for pair in pairs)
    actual = tuple(meetings.get(frozenset(pair)) for pair in pairs)
    order = [depth(e) for e in ids[16:]]
    return (prediction, actual, profile), order


def messages(contacts, seed, swap):
    graph, ids = grow(contacts, seed, swap)
    depth = observe(graph)[-1]
    layers = [[e for e in ids if depth(e) == d] for d in range(9)]

    def replay(word, flip=None):
        state = dict(zip(ids[:8], word))
        for e in ids[8:]:
            a,b = graph[e]
            state[e] = state[a] ^ state[b] ^ int(e == flip)
        return [''.join(str(state[e]) for e in row) for row in layers]

    counts = [Counter() for row in layers]
    for i in range(256):
        frames = replay(map(int, f'{i:08b}'))
        for seen, frame in zip(counts, frames):
            seen[frame] += 1
    print('distinct joint records at depths 0..8', [len(c) for c in counts])
    for d in (7,8):
        print('depth', d, dict(counts[d]))
    print('changed recipients of one fresh flip at depth 7:',
          replay([0]*8, layers[7][0])[-1].count('1'))


def audit():
    worlds, correct, changed, reorder = Counter(), 0, 0, 0
    for contacts in WORLDS:
        result, order = trial(contacts,0)
        other, order2 = trial(contacts,1)
        assert result == other
        reorder += order != order2
        pred, truth, profile = result
        size = 4 if None in pred else 8
        worlds[size] += 1
        correct += sum(a == b for a,b in zip(pred,truth))
        assert profile[size] == (size*8,0)
        for swap in PAIRS:
            (before,after,_),_ = trial(contacts,0,swap)
            assert before == pred
            changed += sum(a != b for a,b in zip(pred,after))
    n = len(WORLDS)
    print('worlds by loop size',dict(worlds),'different schedules',reorder,'/',n)
    print('distance predictions correct',correct,'/',28*n)
    print('predictions broken by swapping future contacts',changed,'/',28*28*n)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--audit',action='store_true')
    p.add_argument('--world',type=int,choices=range(len(WORLDS)),default=2)
    p.add_argument('--seed',type=int,default=0)
    p.add_argument('--swap',type=int,nargs=2,choices=range(8))
    args = p.parse_args()
    if args.audit:
        audit()
    contacts = WORLDS[args.world]
    (pred,actual,profile),order = trial(contacts,args.seed,args.swap)
    print('first exchanges indexed 0..7',contacts)
    print('execution order by inferred depth',order[:20])
    print('extra steps to meet, None means unseen by cutoff')
    for pair,a,b in zip(PAIRS,pred,actual):
        if pair[0] == 0 or a != b:
            print(pair,'predicted',a,'seen',b)
    print('depth  reachable pairs  effective flips (out of 64)')
    for d,(r,e) in enumerate(profile):
        print(f'{d:4} {r:12} {e:15}')
    messages(contacts, args.seed, args.swap)
