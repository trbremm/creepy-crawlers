"""Paired forks of the energy-kit dial walk. Run from repository root."""
from collections import Counter
import copy
import json
import os
from pathlib import Path

import numpy as np
import torch

import dial_energy as kit


def tally(c, tag, risk, reverse, keep):
    c[tag + '_at_risk'] += int(risk.sum())
    for name, mask in [('reverse', reverse & ~keep), ('keep', keep & ~reverse),
                       ('both', reverse & keep)]:
        c[tag + '_' + name] += int((risk & mask).sum())


def trial(part, density, seed):
    d = kit.D.Dial(32, density, seed, part, n=12)
    assert d.k == 1
    moves = np.random.default_rng(500 + seed).choice([-1, 1], (1000, 32))
    alive = np.ones(32, bool)
    lengths = [kit.headlen(d)]
    c = Counter()
    for t, move in enumerate(moves):
        # Dial.tick replaces h and ar; both copies share immutable strips.
        if t:
            other = copy.copy(d)
            other.tick(-move)
            flipped = kit.headlen(other) < .3
            reversal = move != moves[t-1]
            if (t-1) % 8 == 0 and t+8 <= len(moves):
                shadow = other
                actual_loss = np.zeros(32, bool)
                shadow_loss = flipped.copy()
                risk, rev = alive.copy(), reversal.copy()
            elif t <= 992:
                shadow.tick(move)
                shadow_loss |= kit.headlen(shadow) < .3
        d.tick(move)
        lengths.append(kit.headlen(d))
        loss = lengths[-1] < .3
        first = alive & loss
        if t:
            tally(c, 'one', alive, np.where(reversal, loss, flipped),
                  np.where(reversal, flipped, loss))
            tally(c, 'actual', first, reversal, ~reversal)
            c['unavoidable_next'] += int((first & flipped).sum())
            if t <= 992:
                actual_loss |= loss
                if t % 8 == 0:
                    tally(c, 'eight', risk, np.where(rev, actual_loss, shadow_loss),
                          np.where(rev, shadow_loss, actual_loss))
        else:
            assert not first.any()
        if t >= 7:
            c['lookback'] += int(first.sum())
            c['weak_eight_earlier'] += int((first & (lengths[-9] < .5)).sum())
        alive &= ~loss
    c['survive'] = int(alive.sum())
    assert c['survive'] + c['actual_at_risk'] == 32
    assert c['one_both'] == c['unavoidable_next']
    return dict(part=part, density=density, seed=seed, counts=c)


if __name__ == '__main__':
    assert not os.getenv('DHEAT')
    rows = [trial('twoway_s'+str(i), m, s) for m in (.5, 1.)
            for i in (1, 2, 3) for s in range(6)]
    for m in (.5, 1.):
        print(m, sum((r['counts'] for r in rows if r['density'] == m), Counter()))
    Path('energy/results/cajal435.json').write_text(json.dumps(dict(
        numpy=np.__version__, torch=torch.__version__, rows=rows), indent=2)+'\n',
        encoding='utf8')
