"""Resume a fixed Escher reader. No interpretation is attached to a free inlet."""
import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import random
import re

from mendel import escher
from .escher_requests import HOME, pixels, features, read, reverse_order
from .escher_vision import session, SEEDS
from .escher_school import dump


def extend(model, known, heard, pairs=True):
    vocab = set.union(*(features(t,1) for t in known))
    additions = set()
    for text in heard:
        for cue in features(text,2 if pairs else 1):
            if cue.split()[0] not in vocab:
                additions.add(cue)
    grid = model['grid']
    added = sorted(additions-set(grid))
    if len(grid)+len(added)>25:
        raise ValueError('No free inlets for this batch')
    return dict(model,grid=grid+added)


def trace(text, grid, start, sense=None):
    """External audit only. An adjacent word is a candidate, not a parsed noun."""
    tokens = list(re.finditer('[a-z]+',text.lower()))
    for a,b in zip(tokens,tokens[1:]):
        pair = a.group()+' '+b.group()
        if pair in grid[start:]:
            yield dict(span=list(a.span()),word=a.group(),neighbor=b.group(),
                       neighbor_span=list(b.span()),address=grid.index(pair),source_sense=sense)


def practice(model, rows, rounds=24, freeze=False, mask=False):
    rng = random.Random(model['gene']['seed'])
    samples = [(pixels(t,model['grid'],2),plan.split()) for t,plan in rows]
    order = [pair for _ in range(rounds) for pair in rng.sample(samples,len(samples))]
    jobs = []
    for i,h in enumerate(model['heads']):
        lessons = [(x,h['alphabet'].index(words[i] if i<len(words) else None))
                   for x,words in order]
        if mask:
            items = lessons[:len(samples)]
            common = {(tuple(min(a,b) for a,b in zip(x,z)), y)
                      for j,(x,y) in enumerate(items) for z,v in items[:j] if y==v}
            pool = items+sorted(common)
            lessons = [pair for _ in range(rounds) for pair in rng.sample(pool,len(pool))]
        jobs.append(dict(saved=h['state'],lessons=lessons,freeze=freeze))
    next_model = deepcopy(model)
    for h,result in zip(next_model['heads'],session(escher.grow(model['gene']),jobs),strict=True):
        h['state'] = result['state']
    return next_model


def load(*files):
    return dict(line.split('|') for f in files for line in (HOME/(f+'.txt')).read_text().splitlines())


def request(subject,x,y):
    return f'Draw a {subject} with {x} eyes and {y} wings.'


def panel():
    old = load('lessons','contrast')
    bird = load('exam','fresh','reserve')
    words = ('circular','sparkling')
    known = ('ring','star')
    exam = list(product(words,repeat=2))
    lesson = list(product(words,known))+list(product(known,words))
    def both(t):
        return [t, reverse_order(t)]
    def examples(combos,subject,table,flip):
        # Paired illustrations are supplied only in school or for independent grading.
        convention = dict(zip(words,known[::-1] if flip else known))
        return [(s,table[request(subject,convention.get(x,x),convention.get(y,y))])
                for x,y in combos for s in both(request(subject,x,y))]
    return old,bird,[(examples(lesson,'robot',old,i),examples(exam,'bird',bird,i))
                     for i in range(2)]


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    old,bird,worlds = panel()
    history = list(dict.fromkeys(q for t in [*old,*bird] for q in (t,reverse_order(t))))
    prompts = [t for t,_ in worlds[0][1]]
    assert prompts==[t for t,_ in worlds[1][1]]
    assert set(prompts).isdisjoint(history)
    report, checks = [], []
    for seed in SEEDS:
        base = json.loads((HOME/f'learning/reader-{seed}.json').read_bytes())
        initial = read(base,history)
        for arm in ['words','pairs','common']:
            opened = extend(base,old,[t for t,_ in worlds[0][0]],arm!='words')
            vectors = [pixels(t,opened['grid'],2) for t in prompts]
            assert read(opened,history)==initial
            models = []
            for world,(lesson,exam) in enumerate(worlds):
                taught = practice(opened,lesson,mask=arm=="common")
                models.append(taught)
                questions = prompts+history+[t for t,_ in lesson]
                output = read(taught,questions)
                answers = output[:len(prompts)]
                correct = sum(p==g for p,(_,g) in zip(answers,exam))
                retained = sum(a==b for a,b in zip(initial,output[len(prompts):]))
                learned = sum(p==g for p,(_,g) in zip(output[-len(lesson):],lesson))
                entry = dict(seed=seed,arm=arm,world=world,grid=opened['grid'],vectors=vectors,
                             learned=learned,exact=correct,retained=retained,answers=answers)
                print(seed,arm,world,learned,correct,retained,len(history),flush=True)
                report.append(entry)
                if arm=='common':
                    path = out/f'{seed}-{world}.json'
                    path.write_text(json.dumps(taught,separators=(',',':')),'utf8')
                    assert read(json.loads(path.read_bytes()),questions)==output
        # Oppenheimer's three-copy control, only on the final curriculum.
        frozen = practice(opened,worlds[0][0],freeze=True,mask=True)
        before = read(opened,prompts)
        assert before == read(frozen,prompts)
        start = len(base['grid'])
        evidence = dict(seed=seed,frozen=before,swaps=[],
                        trace=[list(trace(t,opened['grid'],start)) for t in prompts])
        for i in range(2):
            target, donor = models[i], models[1-i]
            assert target['grid']==donor['grid']==frozen['grid']
            swapped = deepcopy(target)
            local = deepcopy(target)
            for a,b,c in zip(swapped['heads'],donor['heads'],local['heads']):
                a['state']['weights'] = b['state']['weights']
                for x,y in zip(c['state']['weights'],b['state']['weights']):
                    x[start:25] = y[start:25]
            expected = report[-2+(1-i)]['answers']
            assert read(swapped,prompts)==expected
            partial = read(local,prompts)
            evidence['swaps'].append(dict(recipient=i,donor_matches=sum(
                a==b for a,b in zip(partial,expected)),new_contacts_only=partial,
                all_weights_match=True))
        checks.append(evidence)
        dump(out/'results.json',dict(history=history,worlds=worlds,report=report,checks=checks))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
