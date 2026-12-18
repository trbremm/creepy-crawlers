"""A supervised stack controller coupled to a saved Escher reader."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import random
import re

from mendel import chomsky
from .chomsky_school import worker, SEEDS, EPOCHS
from .escher_requests import HOME, pixels, read_packets
from .escher_school import dump
from .escher_inlets import panel
from .escher_binding import transmit

TOOL = dict(format='escher-clauses-v1')
LEX = {'draw':0,'a':1,'robot':2,'bird':2,'with':3,'and':4,'that':5,
       'unlike':6,'the':7,'are':8,'eyes':9,'wings':10,
       'star':11,'ring':11,'circular':11,'sparkling':11}


def words(text):
    return re.findall('[a-z]+',text.lower())


def encode(text):
    return [LEX.get(t,12) for t in words(text)]


def example(depth, reverse, swap, prefix, school=False, exchange=False):
    """Independent teacher. Only the spelling of the text goes to an exam."""
    names = ['eyes','wings'][::-1 if reverse else 1]
    marks = (['star','ring'] if school else ['sparkling','circular'])[::-1 if swap else 1]
    parts,links,trace = [],[],[]
    def add(word,state,action):
        parts.append(word)
        trace.append((state,LEX[word],action))
        return len(parts)-1

    def clause(side,level,aside=False):
        nouns = []
        for n in range(level+1):
            nested = n>0 or aside
            if nested:
                parent = (0 if aside else 6) if n==0 or (n==1 and not aside) else 11
                add('unlike',parent,14)
                add('the',8,9)
            noun = names[(side+n)%2]
            nouns.append(add(noun,9 if nested else 4,(16 if exchange else 15) if nested else 13))
            add('that',10 if nested else 5,11 if nested else 6)
        # A rotated reference assignment is the artificial second convention.
        refs = nouns[1:]+nouns[:1] if exchange else nouns
        for n in reversed(range(level+1)):
            nested = n>0 or aside
            add('are',11 if nested else 6,12 if nested else 7)
            k = add(marks[(side+n)%2],12 if nested else 7,18 if nested else 17)
            links.append([refs[n],k,not nested])

    if prefix:
        clause(1,0,True)
    add('draw',0,1)
    add('a',1,2)
    add('robot' if school else 'bird',2,3)
    add('with',3,4)
    clause(0,depth)
    add('and',13,4)
    clause(1,depth)
    text = ' '.join(parts).capitalize()+'.'
    text = text.replace('that unlike','that, unlike')
    text = re.sub(r'(circular|sparkling|ring|star) (are|draw)',r'\1, \2',text)
    return dict(text=text,depth=depth,prefix=prefix,links=links),trace


def fixtures(depths, school=False, exchange=False):
    return [example(d,r,s,p,school,exchange) for d in depths for r in (0,1)
            for s in (0,1) for p in (False,True)]


def curriculum(seed,exchange):
    teaching = {}
    for _,trace in fixtures(range(3),True,exchange):
        for state,token,action in trace:
            assert teaching.setdefault((state,token),action)==action
    cells = [(s,t,teaching.get((s,t),0)) for s in range(14) for t in range(13)]
    rng = random.Random(seed+900)
    return [c for _ in range(EPOCHS) for c in rng.sample(cells,len(cells))]


def parse(gene,saved,prompts,cut=None):
    board = chomsky.grow(gene)
    job = dict(saved=saved,tool=TOOL,exam=[encode(t) for t in prompts],cut=cut or {})
    response, = worker(board,[job])
    return response['results']


def packets(reader,prompts,runs):
    # Only emitted occurrences reach the unchanged drawing vocabulary.
    batch = []
    for text,run in zip(prompts,runs,strict=True):
        tokens = words(text)
        cues = [t for t in tokens if t in ('bird','robot','with','and')]
        for noun,mark,visible in run['links']:
            if visible:
                cues.extend([tokens[mark],tokens[noun]])
        batch.append(pixels(' '.join(cues),reader['grid'],2))
    return batch


def interpret(model,prompts,cut=None):
    organ = model['clauses']
    runs = parse(organ['gene'],organ['state'],prompts,cut)
    raw = read_packets(model,packets(model,prompts,runs))
    return [s if r['ok'] else '' for s,r in zip(raw,runs)],runs


def expected(case):
    t = words(case['text'])
    target = {t[n]:t[m] for n,m,visible in case['links'] if visible}
    return f"Draw a bird with {target['eyes']} eyes and {target['wings']} wings."


def evaluate(model,rows,cut=None):
    texts = [row['text'] for row in rows]
    outputs,runs = interpret(model,texts,cut)
    targets = dict(panel()[2][0][1])
    counts = {}
    for row,r,out in zip(rows,runs,outputs,strict=True):
        c = counts.setdefault(row['depth'],[0,0,0,0])
        c[0] += 1
        c[1] += int(r['ok'])
        c[2] += int(r['ok'] and r['links']==row['links'])
        c[3] += int(out==targets[expected(row)])
    return counts,runs,outputs


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    tests = [[row for row,_ in fixtures([0,1,2,3,5,9],exchange=x)] for x in (False,True)]
    texts = [r['text'] for r in tests[0]]
    assert texts==[r['text'] for r in tests[1]]
    dump(out/'cases.json',tests)
    report = []
    for seed in SEEDS:
        reader = json.loads((HOME/f'binding/varied-{seed}.json').read_bytes())
        gene = chomsky.write(seed)
        board = chomsky.grow(gene)
        lessons = curriculum(seed,False)
        middle = len(lessons)//2
        a,b,c,half = worker(board,[dict(lessons=lessons),
            dict(lessons=curriculum(seed,True)),dict(lessons=lessons,freeze=True),
            dict(lessons=lessons[:middle])])
        resumed, = worker(board,[dict(saved=half['state'],lessons=lessons[middle:])])
        assert resumed['state']==a['state']
        assert half['choices']+resumed['choices']==a['choices']
        def attach(result):
            return dict(reader,clauses=dict(gene=gene,state=result['state']))
        normal = attach(a)
        path = out/f'{seed}.json'
        path.write_text(json.dumps(normal,separators=(',',':')),'utf8')
        restored = json.loads(path.read_bytes())
        swapped = deepcopy(restored)
        swapped['clauses']['state']['weights'] = b['state']['weights']
        cases = [('normal',restored,0,{}),('rotated',attach(b),1,{}),
                 ('frozen',attach(c),0,{}),('exchange',swapped,1,{})]
        cases += [(k,restored,0,{k:True}) for k in ('flat','overwrite','erase','split','muteMotor')]
        records = {}
        for label,model,world,cut in cases:
            counts,runs,outputs = evaluate(model,tests[world],cut)
            records[label]=dict(counts=counts,links=[r['links'] for r in runs],outputs=outputs)
            print(seed,label,[sum(c[i] for c in counts.values()) for i in range(4)],flush=True)
            if label=='normal':
                assert parse(gene,a['state'],texts)==runs
                if seed==11:
                    dump(out/'trace.json',runs)
        assert records['rotated']==records['exchange']
        probes,groups = transmit(reader,texts)
        old = read_packets(reader,probes)
        records['old'] = dict(outputs=old,hits=[[[e['j'],e['i']] for e in group if e['take']] for group in groups])
        report.append(dict(seed=seed,records=records))
        dump(out/'results.json',report)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
