"""Evaluate Cajal's delayed growth test with input-face exchange and relocation."""
import json
from pathlib import Path
from statistics import median, mean

SOURCE = Path(__file__).resolve().parents[1]/'log/2026-12-19/0211-kraken-boundary.jsonl'


def analyze(records, start_seed=600):
    assert [r['seed'] for r in records] == list(range(start_seed,start_seed+12))
    complete = [r for r in records if 'missing' not in r]
    result = dict(missing=[r for r in records if 'missing' in r], arms=[])
    if not complete:
        return dict(result, passed=False)
    qualified = set(range(start_seed,start_seed+12))
    passes = []
    for side in range(2):
        def count(k, start, stop, tissue):
            values = []
            for r in complete:
                row = r['rows'][side+k]
                band = set(r['bands'][side])
                assert row['delay'] == (-2 if side == 0 else 2)
                values.append(sum(a in band and start < t <= stop for a,t in
                                  zip(row[tissue+'order'],row[tissue+'times'],strict=True)))
            return values

        def compare(k=0, start=24, stop=144):
            live = count(k,start,stop,'')
            sync = count(k,start,stop,'sync_')
            return [sum(live),sum(sync),sum(a>b for a,b in zip(live,sync))]

        sites = [[],[]]
        for r in complete:
            row = r['rows'][side]
            band = set(r['bands'][side])
            for i,t in zip(r['eligible'],row['onset'],strict=True):
                sites[int(i in band)].append(t)
        cuts = [(r['seed'],r['cuts'][side]) for r in complete if r['cuts'][side]]
        arm = dict(delayed=('right','left')[side], early=compare(0,0,24), late=compare(),
                   clear=compare(2), inverted=compare(4), by68=compare(stop=68),
                   clear68=compare(2,stop=68), band_size=len(sites[1]),
                   first_outside_inside=[median(s) if s else None for s in sites],
                   uncrossed=sum(t<0 for s in sites for t in s), pairs=len(cuts), lags=[])
        if cuts:
            arm['age_gap'] = mean(abs(p['ages'][0]-p['ages'][1]) for _,p in cuts)
        for k in (0,1):
            good = []
            scores = []
            for seed,pair in cuts:
                a,b,c,d = pair['scores'][k]
                scores.append([a,b,c,d])
                if a>d and b<min(a,c):
                    good.append(seed)
            qualified.intersection_update(good)
            means = list(map(mean,zip(*scores)))
            passed = len(cuts)==12 and means[0]>means[3] and means[1]<min(means[0],means[2])
            passes.append(passed)
            arm['lags'].append(dict(lag=3+k,means=means,pass_seeds=good,passed=passed))
        result['arms'].append(arm)
    return dict(result, all_four=sorted(qualified),passed=all(passes))


def report(path=SOURCE):
    rows = [json.loads(l) for l in path.read_bytes().splitlines()]
    return {k:analyze([r[k] for r in rows]) for k in 'xyz'}


if __name__ == '__main__':
    print(json.dumps(report(),indent=2,allow_nan=False))
