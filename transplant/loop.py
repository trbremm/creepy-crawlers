"""Branch on the model's actual ask. Reuse identical measured histories."""
import sys,json
from itertools import product
from .adapt import read,ask,facts,HERE

def episodes(world):
    for r in read('test',world):
        if r['name']!='string-tag': continue
        order,g,a,b=r['case']
        action=r['action']
        for u,v in product('01' if a=='?' else a,'01' if b=='?' else b):
            truth=dict(X=u,Y=v)
            h=r['prompt']+action+'\n'
            if action in 'XY':
                h+=facts([(action,truth[action])])+ask([],g)
            yield dict(case=[order,g,a,b,u,v],action=action,optimal=r['expected'],goal=truth[g],history=h)

def work(world):
    prior={r['prompt']:r['action'] for r in read('test',world) if r['name']=='reply'}
    for e in episodes(world):
        p=e['history']
        if e['action'] in 'XY' and p not in prior:
            yield 'finish',e['case'],p,'01XY',e['goal']
            prior[p]=None
    # Fresh read of the same stable tape after outcome disclosure.
    for r in read('test',world):
        if r['name']!='reply': continue
        order,g,a,b,v=r['case']
        if not any(e['history']==r['prompt'] for e in episodes(world)): continue
        for arm,k,x in [('feedback',g,v),('false',g,str(1-int(v))),('irrelevant','Z',v)]:
            p=r['prompt']+r['action']+'\n'+facts([(k,x)])+ask([],g)
            yield arm,r['case'],p,'01XY',v

def audit(world):
    extra=read('loop',world)
    prior={r['prompt']:r['action'] for r in read('test',world)+extra}
    rows=list(episodes(world))
    for e in rows:
        paid=e['action'] in 'XY'
        y=prior[e['history']] if paid else e['action']
        e.update(final=y,reward=4*int(y==e['goal'])-int(paid),success=e['action']==e['optimal'] and y==e['goal'])
    assert len(rows)==64
    for group in [rows,[e for e in rows if e['optimal'] in 'XY'],[e for e in rows if e['action']==e['optimal'] and e['optimal'] in 'XY']]:
        print(world,len(group),sum(e['success'] for e in group),sum(e['reward'] for e in group),sum(e['final'] in 'XY' for e in group))
    for arm in ['feedback','false','irrelevant']:
        t=[r for r in extra if r['name']==arm]
        print(arm,len(t),sum(r['action']==r['expected'] for r in t),''.join(r['action'] for r in t))
    (HERE/f'episodes-{world}.json').write_text(json.dumps(rows,indent=1)+'\n')

if __name__=='__main__':
    world=sys.argv[1]
    if len(sys.argv)==2:
        from .run import record
        record(world,'loop',work(world))
    audit(world)
