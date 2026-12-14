"""Symbolic lowering to a print surface for the binary reader family."""
import json,sys
from itertools import product
from .grow import GENE,SHORT,develop,HERE
from .adapt import ask,facts,read

def compile_print(gene,case,labels):
    ir=develop(gene)['ir']
    order,g,a,b=case
    table=dict(zip(labels,(a,b)))
    scene=[(k,repr(k if table[k]=='?' else table[k])) for k in order]
    # Each expression describes the source name on the two possible branches.
    ptr={ir['inputs']['goal'][0]:labels}
    expr={ir['inputs'][k][0]:labels[i] for i,k in enumerate('AB')}
    for slot,op,links in ir['steps']:
        if op=='nonzero':
            ptr[slot]=expr[links[0][0]]
            continue
        assert op=='select'
        test,u,v=[p[0] for p in links]
        if u==v==-1:
            addresses=''.join(labels[1-int(c)] for _,_,c in links[1:])
            scene.append(('key',addresses[labels.index(g)]))
            expr[slot]='key'
        else:
            if ptr[test]==labels:
                expr[slot]=(expr[u],expr[v])[labels.index(g)]
            else:
                assert expr[u]+expr[v]==labels and ptr[test]=='key'
                expr[slot]='key'
    return ask(scene,expr[ir['outputs']['action'][0]])

def check(world):
    for r in read('test',world):
        if r['name'] in ('string-stage','string-tag','string-wrong'):
            gene={'string-stage':GENE,'string-tag':SHORT,'string-wrong':[('result','select','goal','B','A')]}[r['name']]
            prompt=compile_print(gene,r['case'],'XY')
            assert prompt==r['prompt']

def follow(world):
    check(world)
    seen=set()
    for e in json.loads((HERE/f'episodes-{world}.json').read_text()):
        p=e['history']
        if e['action']!=e['optimal'] or e['action'] not in 'XY' or p in seen: continue
        seen.add(p)
        yield 'quote',e['case'],p.replace(' = '+e['goal']+'\n',' = '+repr(e['goal'])+'\n'),'01XY',e['goal']
    for order,g in product(['MN','NM'],'MN'):
        case=(order,g,'?','?')
        base=compile_print(SHORT,case,'MN')
        yield 'short',case,base,'01MN',g
        yield 'long',case,compile_print(GENE,case,'MN'),'01MN',g
        for v in '01':
            for k,x in [('digit',v),('string',repr(v))]:
                yield k,(*case,v),base+g+'\n'+facts([(g,x)])+ask([],g),'01MN',v

if __name__=='__main__':
    from .run import record
    world=sys.argv[1]
    batch=list(follow(world))
    assert len(batch)<=50
    record(world,'final',batch)
