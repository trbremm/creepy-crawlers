"""Search framed BOLT codes modulo translation, without scoring the sensor."""
from itertools import product, combinations, accumulate
from collections import Counter
import json

GAP = dict(S=250, M=600, L=1200)


def onsets(word):
    return list(accumulate(map(GAP.get,word),initial=0))


def losses(w):
    x=onsets(w)
    return [x[:i]+x[i+1:] for i in range(len(x))]


def spread(a,b):
    delta=[x-y for x,y in zip(a,b,strict=True)]
    return max(delta)-min(delta)


def search(n):
    codes=[''.join(w) for w in product(GAP,repeat=n-1) if onsets(w)[-1]<=2400]
    sep={(a,b):min(spread(x,y) for x in losses(a) for y in losses(b))
         for a,b in combinations(codes,2)}
    def score(ws):
        return min(sep[ab] for ab in combinations(ws,2))
    hist=Counter()
    best=None
    for ws in combinations(codes,4):
        margin=score(ws)
        hist[margin]+=1
        key=(margin,-sum(onsets(w)[-1] for w in ws))
        if best is None or key>best[0]:
            best=(key,ws)
    return dict(knocks=n,eligible=len(codes),sets=hist.total(),histogram=dict(sorted(hist.items())),
                margin=best[0][0],words=best[1],duration=-best[0][1])


if __name__=='__main__':
    print(json.dumps([search(n) for n in (3,4,5)],indent=2))
