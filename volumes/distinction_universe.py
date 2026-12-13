"""Distinction-gated causal universes (Claude's line next to Codex's causal_universe.py).

Same growth rule as Codex's first universe: initial events take part in exchanges
given by a contact list; afterwards two events that share a direct cause
(siblings) exchange, and the new event carries the XOR of its two parents.

We track every event as a *mask*: the set of initial bits whose XOR it carries.
Over all 2**N starting patterns, a layer can take 2**rank(masks) joint values, so
"preserved history" is a rank over GF(2), with no sampling.

Gates (what may make a new event):
  none     every sibling pair exchanges (Codex's universe)
  differ   only if the result can differ between histories: the two parents do
           not carry the same distinction (mask_a != mask_b, so mask != 0)
  novel    differ, and the new distinction is not already carried by an event
           in its own causal past (the exchange must tell its future something
           its past did not already hold)
  local    per history: only if the two parents carry different values in this
           history (so every made event carries 1, and existence is the record)

Run:
  python volumes/distinction_universe.py --rings        # P1: which rings forget
  python volumes/distinction_universe.py --gates        # P2/P3: gates on 2- and 3-contact worlds
  python volumes/distinction_universe.py --json out.json
"""
import argparse
import json
from collections import defaultdict
from itertools import combinations


# ---------------------------------------------------------------- GF(2) helpers
def rank(masks):
    """Rank over GF(2) of a list of int bitmasks."""
    basis = []
    for m in masks:
        for b in basis:
            m = min(m, m ^ b)
        if m:
            basis.append(m)
    return len(basis)


def odd_part(n):
    v = 0
    while n % 2 == 0:
        n //= 2
        v += 1
    return n, v


# ---------------------------------------------------------------- growth
def grow(n, contacts, gate='none', depth_cap=24, event_cap=200_000, start=None, horizon=None):
    """Grow the universe by layers. Returns dict with per-depth stats.

    Events are processed layer by layer (Codex showed the result does not depend on
    the schedule). `start` (int) is needed only for the 'local' gate.
    """
    mask = [1 << i for i in range(n)]
    depth = [0] * n
    parents = [()] * n
    past = [1 << m for m in mask] if gate == 'novel' and horizon is None else None  # masks seen, as bits
    # with a horizon, an event remembers only the last `horizon` generations of its past
    window = [{m: 0} for m in mask] if gate == 'novel' and horizon is not None else None
    children = defaultdict(list)
    value = (lambda m: bin(m & start).count('1') & 1) if start is not None else None

    def allowed(a, b):
        m = mask[a] ^ mask[b]
        if gate == 'none':
            return True
        if gate == 'local':
            return value(mask[a]) != value(mask[b])
        if m == 0:
            return False
        if gate == 'novel' and window is not None:
            d = max(depth[a], depth[b]) + 1
            return all(window[x].get(m, -10**9) < d - horizon for x in (a, b))
        if gate == 'novel':
            return not (past[a] | past[b]) >> m & 1
        return True

    def make(a, b, d):
        e = len(mask)
        mask.append(mask[a] ^ mask[b])
        depth.append(d)
        parents.append((a, b))
        if past is not None:
            past.append(past[a] | past[b] | (1 << mask[e]))
        if window is not None:
            w = {k: v for x in (a, b) for k, v in window[x].items() if v >= d - horizon}
            for x in (a, b):
                for k, v in window[x].items():
                    if v >= d - horizon and w[k] < v:
                        w[k] = v
            w[mask[e]] = d
            window.append(w)
        return e

    pending = []
    for a, b in contacts:
        if allowed(a, b):
            pending.append(make(a, b, 1))
    layers = [list(range(n))]
    denied = [0]
    while pending and len(layers) <= depth_cap and len(mask) < event_cap:
        layers.append(pending)
        nxt, cut = [], 0
        for e in pending:
            for p in parents[e]:
                for s in children[p]:
                    if allowed(e, s):
                        nxt.append((e, s))
                    else:
                        cut += 1
                children[p].append(e)
        denied.append(cut)
        d = len(layers)
        if len(mask) + len(nxt) > event_cap:  # stop before making a layer past the cap
            pending = nxt
            break
        pending = [make(a, b, d) for a, b in nxt]
    # ends of worldlines: events nobody exchanges with afterwards
    has_child = set(p for e in range(n, len(mask)) for p in parents[e])
    stats = []
    for d, layer in enumerate(layers):
        ms = [mask[e] for e in layer]
        stats.append(dict(
            depth=d,
            events=len(layer),
            history_bits=rank(ms),
            distinct_masks=len(set(ms)),
            ends=sum(e not in has_child for e in layer),
            denied=denied[d] if d < len(denied) else 0,
        ))
    alive = bool(pending)
    return dict(stats=stats, alive=alive, events=len(mask), masks=mask,
                parents=parents, depth=depth, layers=layers)


# ---------------------------------------------------------------- worlds
def ring(n):
    return [(i, (i + 1) % n) for i in range(n)]


def matchings(nodes, banned):
    if not nodes:
        yield ()
        return
    a, *rest = nodes
    for b in rest:
        if frozenset((a, b)) not in banned:
            for tail in matchings([x for x in rest if x != b], banned):
                yield ((a, b),) + tail


BASE8 = ((0, 1), (2, 3), (4, 5), (6, 7))


def two_contact_worlds():
    """Codex's 60 worlds: base pairing plus every second pairing that differs."""
    banned = {frozenset(p) for p in BASE8}
    return [BASE8 + m for m in matchings(list(range(8)), banned)]


def three_contact_worlds():
    """Base pairing plus two more pairings, all edges distinct (3-regular, 8 events)."""
    banned = {frozenset(p) for p in BASE8}
    seconds = list(matchings(list(range(8)), banned))
    worlds, seen = [], set()
    for m2 in seconds:
        b2 = banned | {frozenset(p) for p in m2}
        for m3 in matchings(list(range(8)), b2):
            key = frozenset(frozenset(p) for p in BASE8 + m2 + m3)
            if key not in seen:
                seen.add(key)
                worlds.append(BASE8 + m2 + m3)
    return worlds


def cycles(n, contacts):
    adj = defaultdict(list)
    for a, b in contacts:
        adj[a].append(b)
        adj[b].append(a)
    seen, out = set(), []
    for s in range(n):
        if s in seen:
            continue
        stack, size = [s], 0
        seen.add(s)
        while stack:
            v = stack.pop()
            size += 1
            for w in adj[v]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        out.append(size)
    return tuple(sorted(out))


# ---------------------------------------------------------------- experiments
def brute_history(n, contacts, depth):
    """Distinct joint layer values over all 2**n starts, by direct replay."""
    u = grow(n, contacts, 'none', depth_cap=depth)
    layer = u['layers'][depth]
    rows = set()
    for w in range(1 << n):
        rows.add(tuple(bin(u['masks'][e] & w).count('1') & 1 for e in layer))
    return len(rows)


def rings_experiment(lo=3, hi=16, steps=300):
    out = []
    for n in range(lo, hi + 1):
        u = grow(n, ring(n), 'none', depth_cap=steps)
        hist = [s['history_bits'] for s in u['stats']]
        m, v = odd_part(n)
        pred_final, pred_at = n - 2 ** v, 2 ** v
        # period of the surviving part: smallest p with layer(d+p) == layer(d) late on
        lay = [tuple(u['masks'][e] for e in L) for L in u['layers']]
        period = None
        for p in range(1, steps - 40):
            if lay[-1] == lay[-1 - p]:
                period = p
                break
        brute = brute_history(n, ring(n), min(3, steps)) if n <= 12 else None
        g = grow(n, ring(n), 'differ', depth_cap=steps)
        out.append(dict(differ_fate='alive' if g['alive'] else f"extinct at depth {len(g['stats'])}",
                        n=n, odd=m, two_power=2 ** v, history_bits=hist[:2 ** v + 2],
                        final_bits=hist[-1], predicted_final=pred_final,
                        reaches_final_at=next(d for d, h in enumerate(hist) if h == hist[-1]),
                        predicted_at=pred_at, period=period,
                        brute_depth3=brute, rank_depth3=2 ** hist[3]))
    return out


def forget_experiment(lo=3, hi=13):
    """Novelty gate with a memory horizon: an event checks only the last h generations
    of its causal past. Find the shortest horizon at which each ring dies."""
    out = []
    for n in range(lo, hi + 1):
        full = grow(n, ring(n), 'novel', depth_cap=600)
        first_dying = None
        for h in range(1, 80):
            if not grow(n, ring(n), 'novel', depth_cap=300, horizon=h)['alive']:
                first_dying = h
                break
        live = grow(n, ring(n), 'novel', depth_cap=300, horizon=1)
        out.append(dict(n=n, full_memory_dies_at=len(full['stats']),
                        full_memory_last_bits=full['stats'][-1]['history_bits'],
                        lives_for_ever_below_horizon=first_dying,
                        short_memory_bits=live['stats'][-1]['history_bits'] if live['alive'] else 0))
    return out


def branches_experiment(lo=3, hi=14, depth=20):
    """Every first row at once, one branch per row (owner 12-13 16:15: "allow both states of a bit to
    exist in a parallel universe"). Branches that reach the same layer state merge. plain: each branch
    counts +1. signed: a branch carries (-1)**(number of 1s in its first row), so merging can cancel.
    one_bit: only bit 0 in both states (rest 0), signed."""
    out = []
    for n in range(lo, hi + 1):
        u = grow(n, ring(n), 'none', depth_cap=depth)
        row = dict(n=n, plain_states=[], plain_heaviest=[], signed_states=[], signed_weight=[], one_bit=[])
        for layer in u['layers']:
            ms = [u['masks'][e] for e in layer]
            amp_p, amp_s = defaultdict(int), defaultdict(int)
            for x in range(1 << n):
                key = tuple(bin(m & x).count('1') & 1 for m in ms)
                amp_p[key] += 1
                amp_s[key] += -1 if bin(x).count('1') & 1 else 1
            row['plain_states'].append(len(amp_p))
            row['plain_heaviest'].append(max(amp_p.values()))
            nz = {k: a for k, a in amp_s.items() if a}
            row['signed_states'].append(len(nz))
            # squared weight relative to the start (2**n branches of weight 1 each)
            row['signed_weight'].append(sum(a * a for a in nz.values()) / 2 ** n)
            k0 = tuple(0 for m in ms)
            k1 = tuple(bin(m & 1).count('1') & 1 for m in ms)
            row['one_bit'].append('merged, cancelled' if k0 == k1 else 'apart')
        out.append(row)
    return out


def reversible_experiment(lo=3, hi=16, steps=64):
    """Reversible twin (owner 16:23, many-worlds): s(t+1) = (1+x) s(t) XOR s(t-1), s(-1) = 0.
    Rows are mask lists; ranks give exact counts over all 2**N first rows."""
    out = []
    for n in range(lo, hi + 1):
        prev, cur = [0] * n, [1 << i for i in range(n)]
        half = n // 2
        row = dict(n=n, one_row=[], two_rows=[], half_a=[], half_b=[], shared=[], returns=None)
        first = (tuple(prev), tuple(cur))
        for t in range(steps + 1):
            row['one_row'].append(rank(cur))
            row['two_rows'].append(rank(cur + prev))
            a, b = rank(cur[:half]), rank(cur[half:])
            row['half_a'].append(a)
            row['half_b'].append(b)
            row['shared'].append(a + b - rank(cur))
            nxt = [cur[i] ^ cur[(i + 1) % n] ^ prev[i] for i in range(n)]
            prev, cur = cur, nxt
            if row['returns'] is None and (tuple(prev), tuple(cur)) == first:
                row['returns'] = t + 1
        out.append(row)
    return out


def gates_experiment():
    res = {}
    w2 = two_contact_worlds()
    w3 = three_contact_worlds()
    for name, worlds in (('two', w2), ('three', w3)):
        rows = []
        for gate in ('none', 'differ', 'novel'):
            # three-contact worlds without the novelty gate grow about 7x per layer
            cap = 4 if (name == 'three' and gate != 'novel') else 24
            cap = 24 if gate == 'novel' else cap
            fates, ends_first, per_world = defaultdict(int), [], []
            for c in worlds:
                u = grow(8, c, gate, depth_cap=cap, event_cap=100_000)
                hb = [s['history_bits'] for s in u['stats']]
                ev = [s['events'] for s in u['stats']]
                last = len(hb) - 1
                fate = f'alive at depth {last}' if u['alive'] else f'extinct at depth {last + 1}'
                fates[fate] += 1
                per_world.append(dict(contacts=c, components=cycles(8, c), fate=fate,
                                      history_bits=hb, events=ev,
                                      ends=[s['ends'] for s in u['stats']],
                                      denied=[s['denied'] for s in u['stats']],
                                      distinct_masks=[s['distinct_masks'] for s in u['stats']]))
            rows.append(dict(gate=gate, worlds=len(worlds), fates=dict(fates), per_world=per_world))
        res[name] = rows
    # local gate, per history, on Codex's world 2 (one ring of 8)
    c = w2[2]
    graphs, last = set(), defaultdict(int)
    for w in range(256):
        u = grow(8, c, 'local', start=w)
        graphs.add(tuple(u['parents'][8:]))
        last[len(u['stats']) - 1] += 1
    res['local'] = dict(contacts=c, distinct_graphs=len(graphs), last_depth=dict(last))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rings', action='store_true')
    ap.add_argument('--gates', action='store_true')
    ap.add_argument('--forget', action='store_true')
    ap.add_argument('--branches', action='store_true')
    ap.add_argument('--reversible', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()
    report = {}
    if a.rings or not (a.gates or a.forget or a.branches or a.reversible):
        r = rings_experiment()
        report['rings'] = r
        print('ring  odd*2^v   history bits by depth            final  pred  at  pred  period  brute=rank@3')
        for x in r:
            ok = 'ok' if (x['final_bits'], x['reaches_final_at']) == (x['predicted_final'], x['predicted_at']) else 'MISS'
            print(f"{x['n']:4} {x['odd']:3}*{x['two_power']:<3} {str(x['history_bits']):34} {x['final_bits']:4} {x['predicted_final']:5} "
                  f"{x['reaches_final_at']:3} {x['predicted_at']:4}  {str(x['period']):6} {x['brute_depth3']}={x['rank_depth3']} {ok}  gate differ: {x['differ_fate']}")
    if a.gates:
        g = gates_experiment()
        report['gates'] = g
        for name in ('two', 'three'):
            for row in g[name]:
                print(f"{name}-contact worlds, gate {row['gate']:6}: {row['fates']}")
                sample = row['per_world'][0]
                print('   world 0 history bits', sample['history_bits'][:14])
                print('   world 0 events      ', sample['events'][:14])
        print('local gate, ring of 8:', g['local'])
    if a.forget:
        f = forget_experiment()
        report['forget'] = f
        print('ring  full memory: dies at depth (bits in last layer)  lives for ever if horizon <  bits kept')
        for x in f:
            print(f"{x['n']:4} {x['full_memory_dies_at']:12} ({x['full_memory_last_bits']})"
                  f"{str(x['lives_for_ever_below_horizon']):>34} {x['short_memory_bits']:8}")
    if a.branches:
        b = branches_experiment()
        report['branches'] = b
        for x in b:
            first_zero = next((d for d, w in enumerate(x['signed_weight']) if w == 0), None)
            m, v = odd_part(x['n'])
            merge = next((d for d, t in enumerate(x['one_bit']) if t != 'apart'), None)
            print(f"ring {x['n']:2}: plain states {x['plain_states'][:6]}.. heaviest {x['plain_heaviest'][:6]}..; "
                  f"signed weight {[round(w, 3) for w in x['signed_weight'][:6]]}.. vanishes at depth {first_zero} "
                  f"(predicted {2 ** v}); one bit merges at {merge}")
    if a.reversible:
        r = reversible_experiment()
        report['reversible'] = r
        for x in r:
            print(f"ring {x['n']:2}: two rows min {min(x['two_rows'])}; one row {x['one_row'][:12]} min {min(x['one_row'][1:])}; "
                  f"half {x['half_a'][:10]}; shared between halves {x['shared'][:12]} max {max(x['shared'])}; "
                  f"whole history returns after {x['returns']}")
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(report, f)


if __name__ == '__main__':
    main()
