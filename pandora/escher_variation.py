"""Keep the link representation fixed. Vary robot phrasing and replay the old exams."""
import argparse
import json
from pathlib import Path
from .escher_binding import HOME, SEEDS, lesson, score, dump, read, panel, reverse_order


def vary(row, determiner):
    text = row['text'].replace('make the ', 'make '+determiner+' ')
    return dict(row,text=text)


def relative():
    targets = dict(panel()[2][0][1])
    for a,b in [('eyes','wings'),('wings','eyes')]:
        for x,y in [('sparkling','circular'),('circular','sparkling')]:
            p = {a:x,b:y}
            expected = targets[f"Draw a bird with {p['eyes']} eyes and {p['wings']} wings."]
            yield dict(name='relative',text=f'Draw a bird with {a} that are {x} and {b} that are {y}.',
                       links=[(7,4),(12,9)],expected=expected)
            yield dict(name='give',text=f'Draw a bird. Give the {a} near the {b} a {x} finish and the {b} near the {a} a {y} finish.',
                       links=[(10,5),(19,14)],expected=expected)


def run(folder):
    data = json.loads((folder/'fixtures.json').read_bytes())
    original = data['training'][0]
    exams = data['exams'][0]
    training = [dict(r,links=[tuple(pair) for pair in r['links']]) for r in original]
    for det in ('its','those'):
        training += [vary(r,det) for r in training[:len(original)] if 'make the ' in r['text']]
    for r in exams:
        r['links'] = [tuple(link) for link in r['links']]
    extra = []
    for det in ('both','these'):
        extra.extend(dict(vary(r,det),name=det) for r in exams if r['name']=='after')
    for det in ('the','both','these'):
        for r in exams:
            if r['name']=='after':
                sample = vary(r,det)
                extra.append(dict(sample,name='short-'+det,
                    text=sample['text'].replace('look quite distinctly ',''),
                    links=[(9,5),(17,13)]))
    extra += list(relative())
    front = json.loads((folder/'fronted.json').read_bytes())['exam']
    for row in front:
        row['links'] = [tuple(p) for p in row['links']]
    old,bird,_ = panel()
    history = list(dict.fromkeys(q for t in [*old,*bird] for q in (t,reverse_order(t))))
    results = []
    for seed in SEEDS:
        base = json.loads((folder/f'{seed}.json').read_bytes())
        bank = base['binding']['bank']
        revised = dict(base,binding=dict(lesson(training,base['grid'],seed,bank=bank,context=True),bank=bank))
        path = folder/f'varied-{seed}.json'
        path.write_text(json.dumps(revised,separators=(',',':')),'utf8')
        for arm,model in [('original',base),('varied',json.loads(path.read_bytes()))]:
            result,groups = score(exams+front+extra,model,'learned')
            for r,group in zip(exams+front+extra,groups):
                assert set(r['links']) <= {(e['i'],e['j']) for e in group}
            print(seed,arm,list(result['totals'].values()),flush=True)
            result.update(seed=seed,arm=arm)
            results.append(result)
        assert read(base,history)==read(revised,history)
        dump(folder/'varied.json',dict(extra=extra,results=results))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=HOME/'binding')
    run(parser.parse_args().folder)
