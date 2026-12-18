"""A school for whole requests. No drawing vocabulary in the reader."""
import argparse
import json
from itertools import zip_longest
from pathlib import Path
import random
import re

from mendel import escher
from .escher_vision import session, SEEDS, ROOT
from .escher_school import dump

HOME = ROOT / 'escher/bird'


def features(text, width):
    words = re.findall(r'[a-z]+', text.lower())
    return {' '.join(words[i:i+n]) for n in range(1, width+1)
            for i in range(len(words)-n+1)}


def pixels(text, grid, width):
    active = features(text, width)
    return [int(f in active) for f in grid] + [0]*(25-len(grid))


def study(rows, seed, width, freeze=False, mask=False, rounds=24, stable=False, change=None):
    rng = random.Random(seed)
    requests, answers = zip(*rows)
    grid = sorted(set.union(*(features(t, width) for t in requests)))
    # A single inlet per distinct practice history, shortest cue first.
    histories = {}
    observed = [features(t,width) for t in requests]
    if stable:
        bags = [sorted(re.findall(r'\w+',t)) for t in requests]
        # Keep cues that survive alternate descriptions of identical work.
        for i,row in enumerate(observed):
            for j in range(i):
                if answers[i] != answers[j]:
                    continue
                if stable == 'all' or bags[i] == bags[j]:
                    grid = set(grid) - (row ^ observed[j])
    for f in sorted(grid,key=lambda s:(len(s.split()),s)):
        column = tuple(f in row for row in observed)
        if not all(column):
            histories.setdefault(column,f)
    grid = list(histories.values())
    assert len(grid) <= 25, grid
    inputs = [pixels(t, grid, width) for t in requests]
    heads, jobs = [], []
    for column in zip_longest(*(s.split() for s in answers)):
        alphabet = [None] + sorted(set(column)-{None})
        assert len(alphabet) <= 13
        samples = [(x, alphabet.index(y)) for x,y in zip(inputs,column)]
        if mask:
            # When the same token survives two different descriptions,
            # also practise with only their common cues.
            common = {(tuple(min(a,b) for a,b in zip(x,z)), y)
                      for i,(x,y) in enumerate(samples) for z,v in samples[:i] if y==v}
            samples += sorted(common)
        lessons = [pair for _ in range(rounds) for pair in rng.sample(samples,len(samples))]
        jobs.append(dict(lessons=lessons, freeze=freeze))
        heads.append(dict(alphabet=alphabet))
    gene = escher.contrast(seed) if change is None else escher.reader(seed,change)
    for h, r in zip(heads, session(escher.grow(gene), jobs), strict=True):
        h['state'] = r['state']
    return dict(gene=gene, grid=grid, width=width, heads=heads)


def read(model, prompts, cut=None):
    probes = [pixels(t,model['grid'],model['width']) for t in prompts]
    if 'clauses' in model:
        from .escher_clauses import interpret
        return interpret(model, prompts, cut)[0]
    if 'binding' in model:
        from .escher_binding import transmit
        probes, _ = transmit(model, prompts)
    return read_packets(model, probes, cut)


def read_packets(model, probes, cut=None):
    heads = model['heads']
    jobs = [dict(saved=h['state'], probes=probes, cut=cut or {}) for h in heads]
    results = session(escher.grow(model['gene']), jobs)
    assert all(r['state']==h['state'] for h,r in zip(heads,results))
    answers = []
    for actions in zip(*(r['tests'] for r in results)):
        words = []
        for h,a in zip(heads,actions):
            if a >= len(h['alphabet']):
                words = []
                break
            if a:
                words.append(h['alphabet'][a])
        answers.append(' '.join(words))
    return answers


def reverse_order(text):
    return re.sub(r'with (\w+ eyes) and (\w+ wings)', r'with \2 and \1',text)


def order_school(out):
    """Second lesson. Only robot phrasing varies in practice."""
    out.mkdir(exist_ok=True, parents=True)
    def rows(*files):
        return [s.split('|') for f in files
                for s in (HOME/(f+'.txt')).read_text().splitlines()]
    base = rows('lessons','contrast')
    variants = [(reverse_order(t),p) for t,p in base if 'robot with' in t]
    tests = rows('exam','fresh','reserve')
    swapped = [(reverse_order(t),p) for t,p in tests[1:]]
    prompts, gold = zip(*(tests+swapped))
    assert set(prompts).isdisjoint(t for t,_ in base+variants)
    report = []
    for seed in SEEDS:
        for name in ['common','reverse','all','reorder']:
            practice = base if name=='common' else base+variants
            stable = name if name in ('all','reorder') else False
            model = study(practice,seed,2,mask=True,stable=stable)
            pred = read(model,prompts)
            cases = [(name,pred)]
            if name=='reorder':
                path = out/f'reader-{seed}.json'
                path.write_text(json.dumps(model,separators=(',',':')),encoding='utf8')
                saved = json.loads(path.read_bytes())
                assert read(saved,prompts)==pred
                assert pred[1:len(tests)]==pred[len(tests):]
                for cut in ['split','muteMotor']:
                    cases.append((cut,read(saved,prompts,{cut:True})))
            for arm, outputs in cases:
                ok = [a==b for a,b in zip(outputs,gold,strict=True)]
                record = dict(seed=seed,arm=arm,grid=model['grid'],normal=ok[:9],
                              reversed=ok[11:19],reserve=ok[9:11]+ok[19:],outputs=outputs)
                print(seed,arm,sum(record['normal']),sum(record['reversed']),
                      sum(record['reserve']),flush=True)
                report.append(record)
    dump(out/'order.json',dict(requests=prompts,expected=gold,results=report))


def school(out):
    out.mkdir(exist_ok=True, parents=True)
    rows = [line.split('|') for line in (HOME/'lessons.txt').read_text().splitlines()]
    exam = [line.split('|') for line in (HOME/'exam.txt').read_text().splitlines()]
    extra = [line.split('|') for line in (HOME/'contrast.txt').read_text().splitlines()]
    fresh = [line.split('|') for line in (HOME/'fresh.txt').read_text().splitlines()]
    prompts, gold = zip(*(rows+extra+exam+fresh))
    start = len(rows)+len(extra)
    assert len(set(prompts))==len(prompts)
    report = []
    for seed in SEEDS:
        for name, width in [('bag',1),('pairs',2),('matched',2),('repeat',2),('common',2),('frozen',2)]:
            practice = rows if name in ('bag','pairs') else rows+extra
            model = study(practice,seed,width,name=='frozen',name in ('common','frozen'),
                          96 if name=='repeat' else 24)
            predictions = read(model,prompts)
            cases = [(name,predictions)]
            if name=='common':
                path = out/f'{seed}.json'
                path.write_text(json.dumps(model,separators=(',',':')),encoding='utf8')
                saved = json.loads(path.read_bytes())
                assert read(saved,prompts)==predictions
                for cut in ['split','muteMotor']:
                    cases.append((cut,read(saved,prompts,{cut:True})))
            for arm, pred in cases:
                ok = [a==b for a,b in zip(pred,gold,strict=True)]
                record = dict(seed=seed,arm=arm,practice=sum(ok[:len(practice)]),total=len(practice),
                              exam=ok[start:start+len(exam)],fresh=ok[start+len(exam):],outputs=pred[start:])
                print(seed,arm,record['practice'],record['exam'],record['fresh'],flush=True)
                report.append(record)
    dump(out/'report.json',report)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--saved',type=Path)
    parser.add_argument('--ask')
    parser.add_argument('--order',action='store_true')
    args=parser.parse_args()
    if args.saved and args.ask:
        print(read(json.loads(args.saved.read_bytes()),[args.ask])[0])
    elif args.out:
        (order_school if args.order else school)(args.out)
    else:
        parser.error('Use --out or --saved and --ask')
