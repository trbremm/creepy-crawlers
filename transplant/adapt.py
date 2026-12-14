"""Second protocol. Select on CD and lock before XY. No executed model output."""
import json,sys,hashlib
from itertools import product

from .grow import HERE,cases,reference,develop,GENE

# facts and ask adapted from fe197bb5 agent_shelf/prompt_ops/surfaces.py.
def facts(scene):
    return ''.join(f'>>> {k} = {v}\n' for k,v in scene)

def ask(scene,expr):
    return facts(scene)+f'>>> print({expr})\n'

def surface(mode,case,labels,arm='tag'):
    order,g,a,b=case
    data=dict(zip(labels,(a,b)))
    if arm=='wrong':
        g=labels[1-labels.index(g)]
    # Locally encode each cell without looking at the goal.
    def encode(k):
        v=data[k]
        if v=='?' and arm!='bare': v=k
        return repr(v) if mode=='string' else v
    scene=[(k,encode(k)) for k in order]
    if arm=='stage':
        # Lower address select into an explicit variable assignment.
        ops=[op for _,op,_ in develop(GENE)['ir']['steps']]
        assert ops==['select','nonzero','select']
        scene.append(('key',g))
        g='key'
    if arm=='sham':
        scene.append(('key',g))
    return ask(scene,g)

def read(phase,world):
    return [json.loads(s) for s in (HERE/f'{phase}-{world}.jsonl').read_text().splitlines()]

def items(labels,modes,arms):
    for mode in modes:
        for case in cases(labels):
            for arm in arms:
                yield mode+'-'+arm,case,surface(mode,case,labels,arm),'01'+labels,reference(*case[1:],labels)

def lock():
    scores={}
    for world in ['smol','qwen']:
        rows=read('dev',world)
        assert len(rows)==72
        scores[world]={m:sum(r['action']==r['expected'] for r in rows if r['name']==m+'-tag') for m in ['string','plain']}
    selected=max(['string','plain'],key=lambda m:sum(s[m] for s in scores.values()))
    with (HERE/'lock.json').open('x') as out:
        json.dump(dict(scores=scores,selected=selected,code=hashlib.sha256((HERE/'adapt.py').read_text().encode()).hexdigest()),out,indent=2)

def test(world):
    plan=json.loads((HERE/'lock.json').read_text())
    assert plan['code']==hashlib.sha256((HERE/'adapt.py').read_text().encode()).hexdigest()
    best=plan['selected']
    from .grow import render,policy
    for case in cases('XY'):
        yield 'original',case,render(policy()['full'],case,'XY'),'01XY',reference(*case[1:],'XY')
    yield from items('XY',[best],['tag','wrong','stage','sham','bare'])
    # Transfer the other convention only if a world's own development winner differs.
    if plan['scores'][world][best]<max(plan['scores'][world].values()):
        yield from items('XY',[max(plan['scores'][world],key=plan['scores'][world].get)],['tag'])
    for case in cases('AB'):
        yield 'back',case,surface(best,case,'AB'),'01AB',reference(*case[1:],'AB')
    for order,g,v in product(['XY','YX'],'XY','01'):
        case=(order,g,'?','?')
        base=surface(best,case,'XY')+g+'\n'
        suffix=ask([],g)
        for k,history in [('reply',facts([(g,v)])),('erase',''),('distract',facts([(g,v),('Z',str(1-int(v)))]))]:
            yield k,(*case,v),base+history+suffix,'01XY',v

if __name__=='__main__':
    phase=sys.argv[1]
    if phase=='lock': lock()
    else:
        assert phase in ('dev','test')
        world=sys.argv[2]
        from .run import record
        record(world,phase,items('CD',['string','plain'],['tag']) if phase=='dev' else test(world))
