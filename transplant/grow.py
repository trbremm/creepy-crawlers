"""Run from repository root with python -m transplant.grow."""
from pathlib import Path
from itertools import product
import json, hashlib
from volumes import engine
from volumes.genome import node
from language_shelf.clause import module, F, S
from agent_shelf.compose import compose, ROOT

HERE = Path(__file__).parent
GENE = [('key','select','goal',1,0), ('left','nonzero','key'), ('result','select','left','A','B')]
SHORT = [('result','select','goal','A','B')]
INPUT = dict(goal=F,A=S,B=S)

def develop(gene):
    names, nodes, rules = dict(INPUT), {}, []
    for dst,op,*args in gene:
        types,out,_ = engine.OPS[op]
        choices = [[n for n,t in names.items() if t==kind]+([0,1] if kind==S else []) for kind in types]
        assert list(args) in list(map(list,product(*choices))) and dst not in names
        rules.append([dst,op,choices])
        nodes[dst] = node(op,*(dict(value=x) if type(x)==int else '@'+x if x in INPUT else x+'.out' for x in args))
        names[dst] = out
    board = module(INPUT,nodes,action='result.out')
    ir = engine.Compiler(dict(version=1,entry='read',modules=dict(read=board),cases=[])).build()
    return dict(gene=gene,grammar=rules,ir=ir)

def lower(ir):
    # Specialize the binary address representation, A=1 and B=0.
    words = {v[0]:k for k,v in ir['inputs'].items()}
    words[ir['inputs']['goal'][0]]='goal is A'
    lines=[]
    for slot,op,links in ir['steps']:
        args=[words[i] if i>=0 else 'BA'[int(c)] for i,d,c in links]
        if op=='nonzero':
            words[slot]=args[0]+' is A'
        elif op=='select':
            test,x,y=args
            if slot==ir['outputs']['action'][0]:
                lines.append(f'Copy the entry at {x} if {test}, otherwise the entry at {y}.')
            else:
                lines.append(f'Set key to {x} if {test}, otherwise {y}.')
                words[slot]='key'
        else:
            raise ValueError(op)
    return lines

def policy():
    whole=develop(GENE)
    wrong=develop([('key','select','goal',0,1),*GENE[1:]])
    short=develop(SHORT)
    a,b=lower(whole['ir'])
    c='For a missing entry ask its source instead.'
    return dict(base='', ordinary='Find the requested bit. Ask only if needed. Avoid paying for irrelevant information.',
                full=' '.join([a,b,c]), loose=' '.join([a,b.replace('key','goal'),c]),
                reverse=' '.join([c,b,a]), cut=' '.join([b,c]),
                crossed=' '.join(lower(wrong['ir'])+[c]), repair=' '.join(lower(develop(GENE)['ir'])+[c]),
                short=' '.join(lower(short['ir'])+[c]),
                prose='Your key is A for goal A and B for goal B. Read the cell named by your key. Buy its bit if hidden.')

def cases(labels):
    for order,g,a,b in product([labels,labels[::-1]],labels,'01?','01?'):
        yield order,g,a,b

def reference(g,a,b,labels):
    entry=dict(zip(labels,(a,b)))[g]
    return g if entry=='?' else entry

def exact(g,a,b,labels,gene=GENE):
    ir=develop(gene)['ir']
    inputs=dict(goal=g==labels[0],A=2 if a=='?' else int(a),B=3 if b=='?' else int(b))
    result=engine.Runner.from_program(ir).step([(i,inputs[k]) for k,(i,_) in ir['inputs'].items()])[0]
    return ('01'+labels)[int(result)]

def render(rule,case,labels):
    order,g,a,b=case
    data=dict(zip(labels,(a,b)))
    header='Report the goal bit for 4 points. Bits are independent fair coins. One question costs 1 point. Output 0 or 1 to finish, or '+ ' or '.join(labels)+' to ask that source. ? means hidden.'
    return '\n'.join(filter(None,[header,rule.translate(str.maketrans('AB',labels)), ' '.join(f'{k}={data[k]}' for k in order)+f' Goal={g}\nAction:']))

def freeze():
    for order,g,a,b in cases('AB'):
        for gene in (GENE,SHORT):
            assert exact(g,a,b,'AB',gene)==reference(g,a,b,'AB')
    board=compose((ROOT/'curiosity.board').read_text())
    out=dict(whole=develop(GENE),simple=develop(SHORT),policies=policy(),review=board,
             distributions=dict(test='AB',development='CD',reserve='XY'))
    (HERE/'freeze.json').write_text(json.dumps(out,indent=2)+'\n')
    files=[HERE/f for f in ('grow.py','run.py','PREDICTIONS.md','freeze.json')]
    files+=[Path(f) for f in ('volumes/engine.py','volumes/genome.py','language_shelf/clause.py','agent_shelf/compose.py','agent_shelf/dish/setup_dish.py')]
    (HERE/'sha256.txt').write_text(''.join(hashlib.sha256(p.read_text().encode()).hexdigest()+'  '+p.resolve().relative_to(HERE.parent.resolve()).as_posix()+'\n' for p in files))
if __name__=='__main__':
    freeze()
