"""Independent product judge. Node exits with frozen proposals before scoring."""
import json
import subprocess
import sys
from collections import deque, Counter
from pathlib import Path
from functools import lru_cache

from basis.language import network, run, rows, compile_bit, search, grammar
from volumes.memory_classes import transition

ROOT = Path(__file__).resolve().parents[1]
basis = json.loads((ROOT/'basis/extended.json').read_text())
pick = {'pick': basis['pick']}
digit = {'digit': basis['digit']}


def reference(world, q, x):
    if isinstance(world, int):
        move = (world // 4**(2*q+x)) % 4
        return divmod(move, 2)
    if world == 'wire':
        return 0, x
    if world == 'parity':
        return q ^ x, q ^ x
    if world == 'alarm':
        return x, int(q != x)
    size = {'echo': 2, 'deep': 4, 'long': 16, 'inverse': 16}[world]
    return (2*q+x) % size, (q >= size//2) ^ (world == 'inverse')


def lower(t):
    if not isinstance(t, list):
        return t
    op, a, b, c = t
    assert op == 'pick'
    # digit(u,v,0) = sum, digit(u,v,1) = carry
    a, b, c = map(lower, (a,b,c))
    return ['digit', a, c, ['digit', a, b, c]]


@lru_cache(None)
def prepare(frozen, use_digit):
    cells = json.loads(frozen)
    if use_digit:
        cells = {k: lower(v) for k,v in cells.items()}
    p = network(cells, 'x', digit if use_digit else pick)
    start, move, _ = transition(p, 'x')
    y = list(p['outputs']).index('y')

    def step(state, x):
        new, output = move(state, (x,))
        assert output[y] in ('0','1')
        return new, int(output[y])
    return start, step, len(p['steps'])


def product(world, start, step):
    todo = deque([(0,start,'')])
    seen = set()
    while todo:
        q, state, word = todo.popleft()
        if (q,state) in seen:
            continue
        seen.add((q,state))
        assert len(seen) <= 1024
        for x in (0,1):
            nq, y = reference(world,q,x)
            ns, actual = step(state,x)
            if actual != y:
                return dict(first=word+str(x), expected=int(y), actual=actual)
            todo.append((nq,ns,word+str(x)))
    return dict(edges=len(seen)*2)


def score(world, artifact):
    if 'failure' in artifact:
        return artifact
    cells = artifact['genome']['cells']
    frozen = json.dumps(cells, separators=(',',':'))
    table = artifact['table']
    verdict = product(world, 0, lambda q,x: table[q][x])
    costs = []
    for alt in (False,True):
        start, step, size = prepare(frozen, alt)
        assert product(world,start,step) == verdict
        costs.append(size)
        state, bits = start, ''
        for x in '101100101':
            state, y = step(state,int(x))
            bits += str(y)
        assert bits == artifact['play']
    return dict(**verdict, states=len(table), resets=len(artifact['probes']),
                ticks=sum(len(w) for w,_ in artifact['probes']), comparisons=artifact['calls'],
                bytes=len(frozen), steps=costs)


def judge():
    data = json.loads(subprocess.check_output(['node','ouroboros/run.mjs'],cwd=ROOT))
    part = data['part']
    assert part['target']=='0110' and part['cost']==2
    for shelf, cost in [(pick,2),(digit,1)]:
        found, tries = search(shelf,'ab',cost)
        tree = found[6][1]
        assert found[6][0]==cost
        assert list(run(compile_bit(tree,'ab',shelf),rows(2)))==[0,1,1,0]
        part[next(iter(shelf))] = dict(tree=tree,tries=tries)
    assert list(run(compile_bit(part['tree'],'ab',pick),rows(2)))==[0,1,1,0]
    totals = Counter()
    report = dict(mirror=part, grammar=grammar(pick), examples={}, sweep=[], totals=totals,
                  alarm=data['alarm'], repairs=[])
    for case in data['cases']:
        world, arms = case['id'], case['arms']
        results = {a:score(world,v) for a,v in arms.items()}
        assert results['child']==results['raw']
        if isinstance(world,int):
            report['sweep'].append([world,results])
            for a,r in results.items():
                totals[a]+=int('edges' in r)
            assert 'edges' in results['child']
        else:
            report['examples'][world] = dict(scores=results,child=arms['child'])
            assert ('edges' in results['child']) == (world!='long')
            assert ('edges' in results['cut']) == (world=='wire')
    assert len(report['sweep'])==256
    assert len(data['alarm']['fits'])==2
    for fit in data['alarm']['fits']:
        for alt in (False,True):
            assert product('alarm',*prepare(json.dumps(fit['cells']),alt)[:2])=={'edges':4}
    for t in data['tests']:
        artifact=t.pop('after')
        t['result']=score(t['id'],artifact)
        t['trace']=artifact['trace']
        t['cells']=artifact['genome']['cells']
        success = t['mode']!='cutSplit' and (t['mode'],t['id'])!=('cutEcho','inverse')
        assert ('edges' in t['result'])==success
        report['repairs'].append(t)
    return report


if __name__ == '__main__':
    result = judge()
    out = Path(__file__).with_name('evidence.json')
    if '--save' in sys.argv:
        with out.open('x',encoding='utf8') as f:
            json.dump(result,f,separators=(',',':'))
            f.write('\n')
    else:
        assert json.loads(out.read_text()) == result
    print(result['totals'])
    for name,item in result['examples'].items():
        print(name,item['scores']['child'])
    recoded = json.loads(subprocess.check_output(['node','ouroboros/encoding.mjs'],cwd=ROOT))
    for world, example in zip(('long','inverse'),recoded,strict=True):
        frozen = json.dumps(example['cells'],separators=(',',':'))
        for alt in (False,True):
            start, step, cost = prepare(frozen, alt)
            assert product(world,start,step)=={'edges':32}
            print(world, alt, frozen, cost)
