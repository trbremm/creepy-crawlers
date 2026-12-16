"""Report at the paired lifetime level, counting each oscillator only once per animal."""
from .unary import Path,json,save
from statistics import mean
import sys


def report(files):
    rows=[json.loads(path.read_bytes()) for path in files]
    out={}
    for group in ('parent','child'):
        records=[row[group] for row in rows]
        same=[r for r in records if r['texts'][0]==r['texts'][1]]
        counts=[s.count('.') for r in records for s in r['texts'][:2]]
        out[group]=dict(animals=len(counts),marks=sum(counts),min=min(counts),max=max(counts),
             same=len(same),different_folds=sum(r['paths'][0]!=r['paths'][1] for r in same),
             loops=sum(any(h[i] for h in r['history']) for r in records for i in [0,1]),
             quiet_marks=sum(s.count('.') for r in records for s in r['texts'][4:6]) if group=='parent' else None)
        for k in records[0]['summary']:
            mm=[r['summary'][k]['mm'] for r in records]
            effects=[r['summary']['live']['mm']-m for r,m in zip(records,mm)]
            out[group][k]=dict(mm=mean(mm),gain=mean(effects),wins=sum(d>1e-5 for d in effects),
                                losses=sum(d< -1e-5 for d in effects),peak=max(map(abs,effects)))
    return out


if __name__=='__main__':
    folder=Path(sys.argv[1])
    summary={}
    for label,pat in [('short','18*.json'),('long','long-*.json')]:
        files=sorted(folder.glob(pat))
        if files:
            summary[label]=report(files)
            print(label,summary[label])
    save(folder/'summary.json',summary)

