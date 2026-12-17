"""Cold offspring of connected and isolated first buds. Run with -m."""
import argparse
import json
from pathlib import Path
import torch
from .phenotype_pressure import run
from .bud_life import birth, FAMILIES, Growing, Unary, anatomy
from .council_harmonics import drive

ROOT = Path(__file__).resolve().parents[1] / 'pandora/results/growth'
LABELS = ['LL', 'CC', 'LC', 'CL', 'L0', 'C0', '00', '00-copy']


def parents():
    cards = []
    for record in json.loads((ROOT / 'pressure.json').read_text()):
        new = run(record['pattern'], record['swap'], export=True)
        cards.append(new.pop('cards'))
        assert record == new
    return cards


def children(cards, seed, stimulus, clamp=False):
    K, F, _, _ = anatomy()
    c = Unary(F)
    names = ['both', 'swapped', 'strand', 'neither']
    # birth accepts a full family panel. Keep only the four observed pairs.
    panel = cards + [cards[0]] * (FAMILIES - len(cards))
    counts, bends = birth(c, 1, names, panel)
    n = len(cards) * len(LABELS)
    # The reset control uses founder zero for every pair.
    for i in range(0, n, len(LABELS)):
        counts[i+6:i+8] = counts[6]
        for j, label in enumerate(LABELS[:6]):
            a, b = label
            assert counts[i+j].tolist() == c.read(cards[i//8][a == 'C']['strand'])
            expected = [0., 0.] if b == '0' else cards[i//8][b == 'C']['seed']
            assert bends[i+j, c.docks].tolist() == expected
    h = Growing(c, K, F, seed, counts[:n], bends[:n], ['both']*n)
    assert not h.count.any() and not h.x.any() and not h.charge.any()
    modulation = torch.full((n,), -1)
    dose = torch.full((n,), .1)
    for _, block in drive(stimulus):
        for force in block:
            h.wave(force)
            h.breathe()
            if clamp == 'share':
                h.rna.copy_(h.rna[::8].repeat_interleave(8, dim=0))
            elif clamp:
                h.rna.zero_()
            if not h.count.any():
                assert (h.x == h.x[0]).all()
                changed = (h.rna != h.rna.reshape(-1, 8, h.n)[:, :1].expand(
                    -1, 8, -1).reshape(n, h.n)).any(1)
                modulation[(modulation < 0) & changed] = h.t
            h.learn(dose)
    assert not h.denied.any()
    rows = []
    for i in range(0, n, 8):
        row = {}
        for j, key in enumerate(LABELS):
            k = i+j
            m = int(h.count[k])
            row[key] = dict(events=list(zip(h.when[k,:m].tolist(), h.parents[k,:m].tolist())),
                            end=h.lengths[k].tolist(), pre_rna_vs_LL=int(modulation[k]))
        assert row['00'] == row['00-copy']
        if cards[i//8][0]['strand'] == cards[i//8][1]['strand']:
            for x, y in [('LL','CL'), ('LC','CC'), ('L0','C0')]:
                assert row[x] == row[y]
        rows.append(row)
    return dict(seed=seed, stimulus=stimulus, clamp=clamp, pairs=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--parents', action='store_true')
    args = parser.parse_args()
    torch.set_num_threads(1)
    with torch.no_grad():
        if args.parents:
            result = parents()
        else:
            cards = json.loads((ROOT / 'pressure-cards.json').read_text())
            result = [children(cards, s, w) for s in (4051, 4052, 4053)
                      for w in ('repeat', 'distributed')]
            result.append(children(cards, 4051, 'repeat', True))
            result.append(children(cards, 4051, 'repeat', 'share'))
        print(json.dumps(result, indent=1 if args.parents else None))
