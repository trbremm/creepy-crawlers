"""Denominators and explicit witnesses for scaffold removal."""
import json
from .scaffold_cart import OUT, ARMS


def rows(lo=237,hi=261):
    for seed in range(lo,hi):
        r,c = (json.loads((OUT/f'{tag}{seed}.json').read_bytes()) for tag in ('','cuts-'))
        for twin, cuts in zip(r['twins'],c['twins'],strict=True):
            assert cuts['request']['run']==twin['request']
            twin['intermittent']=cuts['intermittent']['run']
            for name in ('request','intermittent'):
                twin[name].update({k:cuts[name][k] for k in ('before','after')})
        yield r


def score(dataset):
    twins = [t for row in dataset for t in row['twins']]
    records = {}
    for name in (*ARMS,'intermittent','reversed','stable','denied'):
        arms = [t[name] for t in twins]
        def passed(a):
            return a['cut']['first']==a['cut']['moved']==2
        total = dict(first=sum(a['cut']['first'] for a in arms),
                     cut=sum(a['cut']['moved'] for a in arms),
                     live=sum(a['live']['moved'] for a in arms),
                     full=sum(map(passed,arms)),
                     both=[r['seed'] for r in dataset if all(passed(t[name]) for t in r['twins'])],
                     ask=[sum(a['trace'][i][3] for a in arms) for i in range(len(arms[0]['trace']))])
        for stage in ('before','after'):
            if stage in arms[0]:
                total[stage]=sum(a[stage]['moved'] for a in arms)
        if name in ('reversed','stable','denied'):
            total['return_then_release']=sum(passed(t['request']) and
                any(q[3] for q in t[name]['trace'][:-1]) and passed(t[name]) for t in twins)
        diffs = [sum(t[name]['cut']['moved']-t['none']['cut']['moved'] for t in r['twins'])
                 for r in dataset]
        total['vs_none_by_seed']=[sum(d>0 for d in diffs),diffs.count(0),sum(d<0 for d in diffs)]
        records[name]=total
    return records


def reoffer(dataset):
    def passes(x):
        return x['cut']['first']==x['cut']['moved']==2
    pairs=[]
    for row in dataset:
        arms=json.loads((OUT/f"return-{row['seed']}.json").read_bytes())
        for i,twin in enumerate(row['twins']):
            pairs.append((row['seed'],i,passes(twin['fade']),arms[i]))
    eligible=[t for t in pairs if t[2]]
    result=dict(eligible=len(eligible),cold_moved=sum(d['cold']['cut']['moved'] for _,_,_,d in pairs),
                cold_full=sum(passes(d['cold']) for _,_,_,d in pairs))
    for k in ('reverse','stable','cut'):
        tests=[d[k] for _,_,_,d in eligible]
        result[k]=dict(
            moved=sum(x['cut']['moved'] for x in tests),
            full=sum(map(passes,tests)),
            asking=sum(any(t[3] for t in x['trace'][:-1]) for x in tests),
            joint=[[s,i] for s,i,_,d in eligible
                   if any(t[3] for t in d[k]['trace'][:-1]) and passes(d[k])
                   and not d[k]['cut']['calls']],
            ask=[sum(x['trace'][i][3] for x in tests) for i in range(8)])
    return result


if __name__ == '__main__':
    data=list(rows())
    out=dict(first=score(data[:8]),repeat=score(data[8:]),all=score(data),reoffer=reoffer(data))
    print(out['reoffer'])
    (OUT/'summary.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
