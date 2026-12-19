"""Read-only scoring on the frozen action forks. No trace goes back into school."""
from collections import defaultdict
import json
from .seebug_look import HERE, SEEDS

LOG=HERE/'results/2026-12-18'


def blocks(rows):
    groups=defaultdict(list)
    for i,r in enumerate(rows):
        groups[tuple(r[:2])].append(i)
    assert len(groups)==64 and all(len(v)==2 for v in groups.values())
    return groups


def baseline(rows, donor):
    # Both local alternatives executed on actual body and checkpoint.
    # Row fields: layout, fee, disagreement, target, side, live, never, always, ...
    indices=blocks(rows)
    other=blocks(donor)
    schedules=dict(regular=[False]*128,exchange=[False]*128,
                   literal=[bool(r[5][1]) for r in donor],
                   even=[i%2==0 for i in range(128)],
                   odd=[i%2==1 for i in range(128)])
    same_counts=True
    for (layout,fee),ids in indices.items():
        count=sum(rows[i][5][1] for i in ids)
        donors=other[layout,fee]
        same_counts &= count==sum(donor[i][5][1] for i in donors)
        regular=ids[::1 if layout%2 else -1]
        exchange=sorted(ids,key=lambda i:-donor[donors[ids.index(i)]][5][1])
        for name,order in [('regular',regular),('exchange',exchange)]:
            for i in order[:count]:
                schedules[name][i]=True
            assert sum(schedules[name][i] for i in ids)==count
    results={}
    for name,bits in schedules.items():
        chosen=[r[6+int(bit)] for r,bit in zip(rows,bits)]
        results[name]=dict(loss=round(sum(y[3] for y in chosen),5),
                           looks=sum(bits),wrong=sum(y[2]!=2 and y[2]!=r[3] for y,r in zip(chosen,rows)),
                           abstain=sum(y[2]==2 for y in chosen),
                           changes=sum(b!=r[5][1] for b,r in zip(bits,rows)),
                           schedule=''.join(str(int(b)) for b in bits))
    results['raw_counts_match']=same_counts
    results['cheap']=round(sum(r[7 if r[1]==.05 else 6][3] for r in rows),5)
    results['prior']=sum(r[5][0]!=r[3] for r in rows)
    results['abstain']=.4*len(rows)
    return results


def assess(data):
    assert [r['seed'] for r in data]==list(SEEDS)
    out={}
    for i,record in enumerate(data):
        scores=[]
        for j,arm in enumerate(record['arms']):
            donor=data[(i+1)%len(data)]
            ref=baseline(arm['paired'],donor['arms'][j]['paired'])
            ref['donor']=donor['seed']
            scores.append(ref)
        out[str(record['seed'])]=scores
    return out


if __name__=='__main__':
    data=json.loads((LOG/'2046-paid-look.json').read_text())
    print(json.dumps(assess(data),indent=2))
