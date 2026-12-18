"""Inside-out assay. Run python -m pandora.outward_buds [--json]."""
import argparse
from copy import deepcopy
import json
import random
from statistics import median

import torch

from .inherited_skill import Growing, Unary, anatomy, births, inputs, readout

ARMS = ("live", "roots", "uniform", "off")


class Twins(Growing):
    """Only live emits. Replay its birth times in two observer controls."""

    def sprout(self, rows, sites):
        if not len(rows):
            return
        assert (rows % 4 == 0).all()
        roots, neutral = [], []
        for r, s in zip(rows.tolist(), sites.tolist()):
            j = int(self.count[r])
            while s >= self.n:
                s = int(self.parents[r, (s-self.n)//2])
            roots.append(s)
            neutral.append(self.rng[r].choice(self.original + list(range(self.n, self.n+2*j))))
        super().sprout(torch.cat([rows, rows+1, rows+2]),
                       torch.cat([sites, torch.tensor(roots), torch.tensor(neutral)]))


def distances(edges, eligible, parents):
    # Each retained parent edge is a shortcut across its new two-edge detour.
    n = len(edges)
    depth = [0]*n
    hops = [0]*48
    available = 0
    expected = 0.
    for j, s in enumerate(parents):
        assert s in eligible or n <= s < n+2*j
        expected += available/(len(eligible)+2*j)
        u, v = edges[s]
        available += int(u >= 48) + int(v >= 48)
        hops.append(1+min(hops[u], hops[v]))
        depth.extend([1+depth[s]]*2)
        edges.extend([(u, 48+j), (48+j, v)])
    return dict(recursive=sum(s >= n for s in parents), depth=max(depth),
                outer=sum(d > 1 for d in hops), radius=max(hops),
                expected=round(expected, 4))


def cold(h, cut=False):
    z = deepcopy(h)
    if cut:
        z.active[:, z.n:] = 0
        z.refresh()
    return readout(z, True)


@torch.no_grad()
def run(seed):
    K, F, _, _ = anatomy()
    c = Unary(F)
    length, bend = births(c)
    h = Twins(c, K, F, seed, length[:4, 0].repeat(8, 0), bend[:4, 0].repeat(8, 0),
              ['both', 'genome', 'genome', 'genome']*8)
    h.original = h.interior.nonzero().flatten().tolist()
    h.rng = [random.Random(seed*100+r//8) for r in range(h.B)]
    initial = cold(h)
    assert torch.equal(initial[::8], initial[4::8])
    dose = torch.full((h.B,), .1)
    for block, raw in enumerate(inputs(8101, 24, False)):
        x = torch.tensor(raw, dtype=torch.float32)
        dirs = torch.eye(2).repeat_interleave(4, 0).repeat(4, 1)
        if block >= 8:
            dirs = dirs.flip(1)
        for amplitude in x.norm(dim=1)*x[:, 0].sign():
            h.wave(amplitude*dirs)
            h.breathe()
            h.learn(dose)
        if block == 7:
            before = h.count.tolist()
    final = cold(h)
    cut = cold(h, True)
    assert torch.equal(final[3::4], cut[3::4])
    result = []
    for r in range(0, h.B, 4):
        assert torch.equal(initial[r:r+4], initial[r].expand(4, -1, -1))
        assert not h.count[r+3] and torch.equal(h.when[r:r+3], h.when[r].expand(3, -1))
        n = int(h.count[r])
        row = dict(seed=seed, founder=r//8, first='AB'[r//4 % 2],
                   pre=before[r], ticks=h.when[r, :n].tolist(), initial=initial[r].tolist())
        for i, arm in enumerate(ARMS, r):
            sites = h.parents[i, :int(h.count[i])].tolist()
            row[arm] = dict(sites=sites, rms=final[i].tolist(),
                            cut_delta=float((final[i]-cut[i]).abs().mean()),
                            live_delta=float((final[i]-final[r]).abs().mean()),
                            **distances(h.end[i, :h.n].tolist(), h.original, sites))
        assert row['roots']['radius'] <= 1
        result.append(row)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--seeds', type=int, nargs='+', default=[4050, 4051, 4052])
    args = parser.parse_args()
    torch.set_num_threads(1)
    # A-B -> C, A-C -> D, A-D -> E, C-D -> F. Only F is two hops out.
    toy = distances([(0, 1)], [0], [0, 1, 3, 4])
    assert (toy['depth'], toy['outer'], toy['radius']) == (3, 1, 2)
    rows = [row for seed in args.seeds for row in run(seed)]
    if args.json:
        print(json.dumps(rows, allow_nan=False))
    else:
        print('seed founder first before/total recursive depth radius outer expected uniform roots_delta off_delta cut_delta')
        for row in rows:
            a = row['live']
            print(row['seed'], row['founder'], row['first'], f"{row['pre']}/{len(row['ticks'])}",
                  a['recursive'], a['depth'], a['radius'], a['outer'], a['expected'],
                  row['uniform']['outer'], row['roots']['live_delta'], row['off']['live_delta'], a['cut_delta'])

        print('Totals by seed: births, recursive, outer, expected on live histories, uniform outer, first site changed')
        for seed in args.seeds:
            group = [r for r in rows if r['seed'] == seed]
            print(seed, sum(len(r['ticks']) for r in group),
                  *[sum(r['live'][k] for r in group) for k in ('recursive', 'outer', 'expected')],
                  sum(r['uniform']['outer'] for r in group),
                  sum(a['live']['sites'][:1] != b['live']['sites'][:1]
                      for a, b in zip(group[::2], group[1::2])))
        for arm, k in [('roots', 'live_delta'), ('off', 'live_delta'), ('live', 'cut_delta')]:
            print(arm, k, median(r[arm][k] for r in rows))
        print('roots closer than off', sum(r['roots']['live_delta'] < r['off']['live_delta'] for r in rows))
