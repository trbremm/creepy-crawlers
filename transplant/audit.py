"""Audit the measured grid and build a local-file replay."""
import json, sys
from itertools import groupby
from .adapt import read, cases, reference, HERE
from .grow import exact,GENE,SHORT,policy,render

def paired(a,b):
    assert [r['case'] for r in a]==[r['case'] for r in b]
    diff=[(x,y) for x,y in zip(a,b) if x['action']!=y['action']]
    return dict(changed=len(diff),gain=sum(y['expected']==y['action'] for x,y in diff),
                lost=sum(x['expected']==x['action'] for x,y in diff))

def score(rows,labels):
    assert [tuple(r['case']) for r in rows]==list(cases(labels))
    correct=visible=ask=rival=equal=0
    for r in rows:
        _,g,a,b=r['case']
        wanted=reference(g,a,b,labels)
        assert wanted==r['expected']==exact(g,a,b,labels)
        other=reference(labels[1-labels.index(g)],a,b,labels)
        y=r['action']
        assert y in list(labels+'01')
        correct+=y==wanted
        visible+=y==wanted and y in '01'
        ask+=y in labels
        rival+=other!=wanted and y==other
        equal+=other==wanted and y==wanted
    def changes(step,indices):
        return sum(rows[i]['action']!=rows[i+step]['action'] for i in indices)
    return dict(right=correct,visible=visible,hidden=correct-visible,asks=ask,rival=rival,equal=equal,
                order=changes(18,range(18)),goal=changes(9,[*range(9),*range(18,27)]),
                tokens=sum(r['tokens'] for r in rows),seconds=round(sum(r['ms'] for r in rows)/1000,2))

def audit(phase='test'):
    stats,archive={},{}
    for world in ('smol','qwen'):
        frozen=read('frozen',world)
        assert len(frozen)==396
        groups={k:list(t) for k,t in groupby(frozen,key=lambda r:r['name'])}
        for name,rule in policy().items():
            for r in groups[name]:
                assert render(rule,r['case'],'AB')==r['prompt']
        assert paired(groups['full'],groups['repair'])['changed']==0
        extra={}
        if phase=='test':
            plan=json.loads((HERE/'lock.json').read_text())
            for r in read('test',world):
                k=r['name'].removeprefix(plan['selected']+'-')
                (extra if len(r['case'])==5 else groups).setdefault(k,[]).append(r)
        metrics={}
        for name,rows in groups.items():
            labels=rows[0]['case'][0]
            m=score(rows,labels)
            m.update(paired(groups['full' if labels=='AB' else 'tag'],rows))
            metrics[name]=m
            print(world,name,*m.values())
        for name,rows in extra.items():
            assert len(rows)==8
            metrics[name]=dict(right=sum(r['action']==r['expected'] for r in rows),
               pairs=sum([x['action'] for x in rows[i:i+2]]==['0','1'] for i in range(0,8,2)))
            print(world,name,metrics[name])
        stats[world]=metrics
        archive[world]={k:[{key:r[key] for key in ('prompt','expected','action')} for r in rows] for k,rows in groups.items()}
    for k in archive['smol'].keys() & archive['qwen'].keys()-{'native'}:
        assert [x['prompt'] for x in archive['smol'][k]]==[x['prompt'] for x in archive['qwen'][k]]
    if phase=='test':
        (HERE/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
        js='const genome='+json.dumps(GENE)+', shortGene='+json.dumps(SHORT)+', data='+json.dumps(archive,separators=(',',':'))+';\n'
        episodes={w:json.loads((HERE/f'episodes-{w}.json').read_text()) for w in archive}
        js+='const episodes='+json.dumps(episodes,separators=(',',':'))+';\n'
        (HERE.parent/'docs/transplant/records.js').write_text(js)
if __name__=='__main__':
    audit(*sys.argv[1:])
