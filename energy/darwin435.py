"""Run from root with DHEAT unset: python -B energy/darwin435.py."""
import copy
import json
import os
from pathlib import Path
import numpy as np
import torch
import dial_energy as kit

OUT = Path(__file__).parent / "results"


def balance(key, incoming, keep, reverse):
    """For each requested direction, standardize within matching cells."""
    counts = []
    for side in (1, -1):
        a = incoming == side
        # Continuing requests side after side, reversing requests side after -side.
        n = np.bincount(key, weights=a)
        m = np.bincount(key, weights=~a)
        y = np.bincount(key, weights=a & keep)
        z = np.bincount(key, weights=~a & reverse)
        shared = (n > 0) & (m > 0)
        w = np.minimum(n, m)[shared]
        counts.append([w.sum(), (w*y[shared]/n[shared]).sum(),
                       (w*z[shared]/m[shared]).sum(), y[~shared].sum(), z[~shared].sum()])
    return dict(zip(('weight', 'keep', 'reverse', 'outside_keep', 'outside_reverse'),
                    np.sum(counts, axis=0).tolist()))


def walk(part, seed, density, expected):
    dial = kit.D.Dial(32, density, seed, part, n=12)
    assert dial.k == 1
    moves = np.random.default_rng(500+seed).choice([-1, 1], (1000, 32))
    vec = np.empty((1001, 32, 2), dtype=np.float32)
    vec[0] = dial.vec()
    alternate = np.zeros(moves.shape, bool)
    for t, cmd in enumerate(moves):
        if density == .5 and t:
            other = copy.copy(dial)
            other.tick(-cmd)
            alternate[t] = kit.headlen(other) < .3
        dial.tick(cmd)
        vec[t+1] = dial.vec()
    length = np.hypot(*vec.transpose(2, 0, 1))
    angle = np.arctan2(vec[:-1,:,1], vec[:-1,:,0])*6/np.pi
    alive = np.logical_and.accumulate(length >= .3, axis=0)
    first = alive[:-1] & ~alive[1:]
    assert not first[0].any()
    assert alive[-1].sum() == expected['survive']
    result = dict(survived=int(alive[-1].sum()))
    if density == .5:
        risk = alive[:-1].copy()
        risk[0] = False
        previous = np.roll(moves, 1, axis=0)[risk]
        forward = moves[risk] == previous
        keep = np.where(forward, first[risk], alternate[risk])
        reverse = np.where(forward, alternate[risk], first[risk])
        stats = dict(one_at_risk=len(keep), one_keep=int((keep & ~reverse).sum()),
                     one_reverse=int((reverse & ~keep).sum()), one_both=int((keep & reverse).sum()))
        assert all(expected[k] == v for k,v in stats.items()), stats
        pos = np.rint(angle[risk]*10).astype(int) % 120
        strength = np.floor(length[:-1][risk]*20).astype(int)
        result.update(stats, position=balance(pos,previous,keep,reverse),
                      strength=balance(pos+120*strength,previous,keep,reverse))
    return result, angle, length[:-1], alive[:-1], first


def compare(part, seed, archive):
    half, unit = [walk(part,seed,d,archive[part,seed,d]) for d in (.5,1.)]
    gap = abs((half[1]-unit[1]+6)%12-6)
    both = half[3] & unit[3]
    assert np.isfinite(gap[both]).all()
    pairs = {}
    for limit in (.05, .1, .25, 6.):
        same = both & (gap <= limit)
        pairs[str(limit)] = dict(n=int(same.sum()), half=int(half[4][same].sum()),
                                 unit=int(unit[4][same].sum()),
                                 shorter=int((half[2][same]<unit[2][same]).sum()),
                                 difference=float(np.sum((half[2]-unit[2])[same],dtype=float)))
    return dict(part=part,seed=seed,half=half[0],unit=unit[0],pairs=pairs)


if __name__ == '__main__':
    assert not os.getenv('DHEAT')
    archive = {(r['part'],r['seed'],r['density']):r['counts']
               for r in json.loads((OUT/'cajal435.json').read_bytes())['rows']}
    rows = []
    for part in ('twoway_s1','twoway_s2','twoway_s3'):
        for seed in range(6):
            rows.append(compare(part,seed,archive))
        print(part, len(rows), flush=True)
    (OUT/'darwin435.json').write_text(json.dumps(dict(numpy=np.__version__,torch=torch.__version__,
                                              rows=rows),indent=2)+'\n',encoding='utf8')
