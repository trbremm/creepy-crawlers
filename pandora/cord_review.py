"""Read completed paired days only. Never load a controller or write a checkpoint."""
import argparse
import json
from pathlib import Path
from statistics import mean


def summarize(rows, i):
    def gain(group, metric, candidate, baseline, path='long'):
        records=[r['arms'][path][i][metric] for r in group]
        ref=sum(x[baseline] for x in records)
        return round(100*(1-sum(x[candidate] for x in records)/ref),3) if ref else None

    blocks=[rows[k:k+9] for k in range(0,len(rows)-8,9)]
    result={}
    for path in ('long','short','rest'):
        result[path]=dict(
            cells=round(mean(r['arms'][path][i]['tiles'] for r in rows),4),
            first_gain_vs_short=gain(rows,'first','long','short',path),
            first_gain_vs_rest=gain(rows,'first','long','rest',path))
    result['blocks']=len(blocks)
    result['better_first_blocks']=sum((gain(b,'first','long','short') or 0)>0 for b in blocks)
    result['better_update_blocks']=sum((gain(b,'wake','learned','keep') or 0)>0 for b in blocks)
    result['update_gain_vs_fixed']=gain(rows,'wake','learned','fixed')
    result['update_gain_vs_keep']=gain(rows,'wake','learned','keep')
    result['by_response']={v:gain([r for r in rows if r['test']==v],'wake','learned','keep')
                           for v in sorted({r['test'] for r in rows})}
    result['training_boundary_crossings']=sum(r['waking'][i]['hits'] for r in rows)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('days',type=int)
    args=parser.parse_args()
    if args.days<1:
        parser.error('Choose at least one completed day')
    rows=[]
    for n in range(1,args.days+1):
        row=json.loads((args.folder/f'day-{n:06}.json').read_bytes())
        if row['day']!=n:
            raise ValueError('Day number mismatch')
        rows.append(row)
    print(json.dumps({name:summarize(rows,i) for i,name in enumerate(('yin','yang'))},indent=2))
