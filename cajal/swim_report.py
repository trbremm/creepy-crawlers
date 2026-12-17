"""Retrospective measurements only. No path to either brain."""
from pathlib import Path
import json
from statistics import mean, correlation
from collections import Counter


def summarize(data):
    for start, stop in [(0,60),(120,180),(180,240)]:
        window = data['world'][start:stop]
        print(start, 'population', round(mean(w[0] for w in window)/256, 3))
        for eye in data['evidence']:
            rows = eye['rows'][start:stop]
            hits = [sum(r[i][1] > .25 for r in rows) for i in range(3)]
            visits = Counter(r[0][0] for r in rows)
            print(eye['seed'], hits, 'distinct', len(visits), visits.most_common(3))
    for eye in data['evidence']:
        signal = eye['trace']
        hits = sum(max(signal[i:i+10])-min(signal[i:i+10])>.25 for i in range(0,400,10))
        lags = [(correlation(signal[:-k], signal[k:]), k) for k in range(1,101)]
        print('arm, cell',eye['top']//32+1,eye['top']%32,'later hits',hits,
              'extrema',min(lags),max(lags[2:]),'lag1',lags[0])
    print('last world',data['world'][-1])


def assessment(d):
    eyes = d['evidence']
    print('favourites', Counter(e['top']//32+1 for e in eyes))
    for start in [0,120,180]:
        print('hits',start,[sum(r[j][1]>.25 for e in eyes for r in e['rows'][start:start+60])
                            for j in range(3)])
    print('opportunity %', [round(100*mean(d['opportunities'][i:i+32])/180,1)
                             for i in range(0,256,32)])
    print('lag 25 or 26',sum(k in (25,26) for k,r in d['peaks']),
          'of which r>.6',sum(k in (25,26) and r>.6 for k,r in d['peaks']))
    for j in range(3):
        hist=Counter()
        for e in eyes:
            visits=Counter(row[j][0] for row in e['rows'][180:])
            i=min(k for k in visits if visits[k]==max(visits.values()))
            hist[d['peaks'][i][0]]+=1
        print('peak lags by observer type',j,hist)
    print('selections', [(e['top']//32+1,e['top']%32,d['peaks'][e['top']][0]) for e in eyes])


def chart(d):
    def entry(e):
        rows=e['rows'][180:]
        return dict(seed=e['seed'], top=e['top'], picks=[r[0][0] for r in rows],
                    trace=[round(x,5) for x in e['trace'][:100]],
                    hits=sum(r[0][1]>.25 for r in rows), random=sum(r[2][1]>.25 for r in rows))
    return [entry(e) for e in d['evidence']]


def read(run):
    return json.loads(Path(__file__).with_name('swim-'+run+'.json').read_bytes())


if __name__ == '__main__':
    data = {}
    for run in ('first','rotate','more'):
        d=read(run)
        print(run)
        assessment(d)
        if run!='more':
            data[run]=chart(d)
            summarize(d)
    Path('docs/kraken/watch-data.js').write_text('const watchData='+json.dumps(data)+';\n')
