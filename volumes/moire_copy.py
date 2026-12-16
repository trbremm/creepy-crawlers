"""Exact threshold intervals for the old masks and a repeated aperture."""
import json
from fractions import Fraction
from moire_genome import features, grow, target


def search():
    shared = []
    counts = {16:0, 8:0}
    for w in range(1,9):
        x = features(w)['overlap']
        total = int(x[0].sum())
        assert (x.sum(axis=1) == total).all()
        def limits(p,h,s,task):
            light = x @ grow((w,p,h,s))
            y = target(task)
            return int(light[~y].max()), int(light[y].min())
        for p in (4,8,16):
            for h in range(1,p):
                for s in range(p):
                    for task in counts:
                        lo,hi = limits(p,h,s,task)
                        counts[task] += int(lo < hi)
                        if (w,p,h,s,task)==(4,4,2,0,8):
                            silent = [lo,hi]
        for h in range(1,8):
            for s in range(16):
                parent = limits(16,h,s,16)
                child = limits(8,h,s%8,8)
                lo,hi = max(parent[0],child[0]),min(parent[1],child[1])
                if lo < hi:
                    shared.append(dict(width=w,opening=h,start=s,parent=parent,child=child,
                                       total=total,threshold=str(Fraction(lo+hi,2*total)),
                                       gap=str(Fraction(hi-lo,total))))
    return dict(strict=counts,silent=silent,shared=sorted(shared,key=lambda r:-Fraction(r['gap'])))


if __name__ == '__main__':
    print(json.dumps(search(),indent=2))
