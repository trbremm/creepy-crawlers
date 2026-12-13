"""Grow a second tap only when one leaves indistinguishable histories."""
from itertools import combinations
import json

from .growth import (LAYOUTS, TAPS, TIMES, averages, build, collect, decide,
                     pulses, score, separated)


def merge(data, keys, times=TIMES):
    return [(x, base+tuple(data[t][i][j][1][-1] for i in keys))
            for t in times for j,(x,base) in enumerate(data[t]["base"])]


def choose(data, keys):
    # Every port comes from the original board. No feeding a bud back in.
    def count(subset):
        return separated(merge(data,subset)).bit_count()
    greedy = ()
    path = []
    for _ in range(2):
        options = [greedy+(i,) for i in keys if i not in greedy]
        best = max(options,key=count)
        if count(best)>count(greedy):
            greedy = best
        path.append(greedy)
    optimum = max([(),*((i,) for i in keys),*combinations(keys,2)],key=count)
    return path+[optimum]


def sweep():
    results = []
    for layout in LAYOUTS:
        runner = build(layout,range(4))
        cal = collect(runner,pulses(34,4))
        tap = decide(layout,4,cal[4])["schedule"]
        one,two,best = choose(cal,range(4))
        w1,w2,wb = choose(cal,TAPS)
        paths = dict(base=(),middle=(tap,),one=one,two=two,best=best,
                     matched=tuple(TAPS[i] for i in two),wire1=w1,wire2=w2,optimal_wire=wb)
        records = []
        for seed in (35,36,37):
            test = collect(runner,pulses(seed,8))
            records.append({k:dict(pooled=score(merge(cal,p),merge(test,p)),
                                   by_time=[score(merge(cal,p),merge(test,p,[t]))[0] for t in TIMES])
                            for k,p in paths.items()})
        means = {k:{m:averages([r[k][m] for r in records]) for m in ("pooled","by_time")}
                 for k in paths}
        results.append(dict(lags=layout,paths=paths,means=means,runs=records))
    return results


if __name__=="__main__":
    print(json.dumps(sweep()))
