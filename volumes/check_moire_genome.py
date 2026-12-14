"""Independent audit using stripe edge intersections and circular window sums."""
from pathlib import Path
import json
from fractions import Fraction
from functools import lru_cache
import numpy as np


@lru_cache(None)
def bins(width, quarter):
    out = np.zeros((256,16), dtype=np.int64)
    for i, row in enumerate(out):
        a,b = divmod(i,16)
        for k in range(65):
            left = (16*k-a)*65
            start = max(left,0)
            end = min(left+65*width,66560)
            phase = b*64+quarter*16
            for j in range((start+phase)//1024,(end+phase)//1024+1):
                edge = j*1024-phase
                lo, hi = max(start,edge), min(end,edge+64*width)
                if lo < hi:
                    row[lo//4160] += hi-lo
                    if lo//4160 != (hi-1)//4160:
                        spill = hi%4160
                        row[lo//4160] -= spill
                        row[(hi-1)//4160] += spill
    return out


def read(gene, quarter=0):
    w,p,h,s = gene
    x = bins(w,quarter).reshape(256,-1,p).sum(axis=1)
    return 2*np.roll(x,-s,axis=1)[:,:h].sum(axis=1)-x.sum(axis=1)


def truth(period, shift=0):
    return np.array([min((i//16+shift-i%16)%period,(i%16-i//16-shift)%period)<=1
                     for i in range(256)])


rows = json.loads(Path(__file__).with_name('results').joinpath('moire_genome.json').read_text())
for row in rows:
    w,p,h,s = row['gene']
    train = row['train']
    for key in ('held','unchanged','edited','-1','1'):
        if key not in row:
            continue
        scores = read((w,p,h,s-2 if key=='edited' else s),int(key) if key in ('-1','1') else 0)
        labels = truth(row['period'],2 if key in ('unchanged','edited') else 0)
        signed = np.where(labels,scores,-scores)
        keep = np.ones(256,bool)
        if key=='held':
            keep[train] = False
            assert Fraction(int(min(signed[train])),int(sum(bins(w,0)[0]))) == Fraction(row['margin'])
        misses = np.flatnonzero(keep & ((scores>0)!=labels))
        assert row[key] == dict(errors=len(misses), ties=int(sum(scores[keep]==0)),
            first=list(divmod(int(misses[0]),16)) if len(misses) else None,
            min_signed=int(min(signed[keep])))
print('Replayed',len(rows),'recipes including controls and all recorded interventions')
for period in (16,8):
    y = truth(period)
    counts = [0,0]
    for w in range(1,9):
        for p in (4,8,16):
            for h in range(1,p):
                for s in range(p):
                    score = read((w,p,h,s))
                    if np.array_equal(score>0,y):
                        counts[0] += 1
                        counts[1] += int(0 not in score)
    print('period',period,'perfect, strict',counts)
print('opposite winner scores',np.unique(read((4,4,2,0)),return_counts=True))
