"""Search short grating recipes on saved splits. Output JSON to stdout."""
import json
from fractions import Fraction
from pathlib import Path
import numpy as np
from moire_width import A, B, N, SIZE, sheets, features


def grow(gene):
    width, repeat, opening, start = gene
    return ((np.arange(N) - start) % repeat < opening).astype(int)


def jitter(width, quarter):
    a = sheets(64, width)
    b = np.roll(sheets(65, width), -quarter * (SIZE // (65*N*4)), axis=1)
    return np.array([(a[i] & b[j]).reshape(N, -1).sum(axis=1) for i, j in zip(A, B)])


def target(period, center=0):
    return (B-A-center+1) % period < 3


def select(fields, train, labels):
    winners = {}
    for w, x in fields.items():
        genes = [(w,p,h,s) for p in (4,8,16) for h in range(1,p) for s in range(p)]
        light = x[train]
        total = light.sum(axis=1)
        assert np.all(total == total[0]) and total[0] > 0
        scores = (2*np.array(list(map(grow, genes))) - 1) @ light.T
        margins = (scores * np.where(labels[train], 1, -1)).min(axis=1)
        for gene, m in zip(genes, margins):
            value = Fraction(int(m), int(total[0]))
            for arm in ['free'] + (['half'] if w == 8 else []) + (['once'] if gene[1] == 16 else []):
                if arm not in winners or value > winners[arm][0]:
                    winners[arm] = value, gene
    return winners


def assess(x, gene, labels, indices):
    holes = grow(gene)
    transmission = x @ holes
    score = transmission - x @ (1-holes)
    wrong = indices[(score[indices] > 0) != labels[indices]]
    return dict(errors=len(wrong), first=divmod(int(wrong[0]), N) if len(wrong) else None,
                ties=int((score[indices] == 0).sum()), min_signed=int(np.where(labels, score, -score)[indices].min()))


def run():
    old = json.loads(Path(__file__).with_name('results').joinpath('moire_width.json').read_text())
    fields = {w:features(w)['overlap'] for w in range(1,9)}
    frozen = []
    for row in old['4']['rows']:
        if row['task'] == 'shift':
            continue
        period = 16 if row['task'] == 'single' else 8
        train = np.array(row['train'])
        winners = select(fields, train, target(period))
        frozen.append((row['seed'], period, train, winners))
    all_pairs = np.arange(N*N)
    stress = {}
    for seed, period, train, winners in frozen:
        test = np.setdiff1d(all_pairs, train)
        for arm, (margin, gene) in winners.items():
            w,p,h,s = gene
            x = fields[w]
            result = dict(seed=seed, period=period, arm=arm, gene=gene, margin=str(margin),
                          mask=''.join(map(str, grow(gene))), train=train.tolist(),
                          held=assess(x,gene,target(period),test))
            if arm == 'free':
                result['unchanged'] = assess(x,gene,target(period,2),all_pairs)
                result['edited'] = assess(x,(w,p,h,(s-2)%p),target(period,2),all_pairs)
                for q in (-1,1):
                    if (w,q) not in stress:
                        stress[w,q] = jitter(w,q)
                    result[str(q)] = assess(stress[w,q],gene,target(period),all_pairs)
            yield result


if __name__ == '__main__':
    print(json.dumps(list(run()), indent=2))
