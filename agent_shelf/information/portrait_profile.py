"""Two sentences in order: feeding policy, then growth profile."""
import argparse
import json
from itertools import product
from pathlib import Path
import numpy as np
from portrait import ROOT, pair, encode, route, read, queries, compile_genome, ACTIONS, PHRASES

TRAIN = [
    [('A cautious forager','A reckless hunter seeker'),
     ('It seeks food and fears hunters','It seeks hunters and fears food'),
     ('A creature attracted to food but repelled by predators',
      'A creature attracted to predators but repelled by food')],
    [('A compact body','An expansive body'),
     ('Small and subdued','Large and intense'),
     ('Its nerves grow close together and fire weakly',
      'Its nerves spread far apart and fire strongly')]]
TEST = [('It chases food and runs from hunters','It chases hunters and runs from food'),
        ('A timid food seeker','A bold predator seeker')]
SIZE = ['A tiny, quiet crawler','A big, powerful crawler']


def expand(a,b):
    return [ACTIONS[2*a].format('food'), ACTIONS[2-2*a].format('hunter'),
            *(p[b] for p in PHRASES[0])]


def fit(groups, delta):
    x = np.array([delta(pair([],s)) for group in groups for s in group])
    return x.T @ np.linalg.solve(x@x.T+.001*np.eye(len(x)), [-1,1]*len(groups))


def main(out, request):
    rows = [('custom',*request,None)] if request else [
        (f'{i}-{a}-{b}',TEST[i][a],SIZE[b],[0,1,2*a,2-2*a]+[b]*4)
        for i,a,b in product(range(2),repeat=3)]
    prototypes = [expand(a,b) for a,b in product(range(2),repeat=2)]
    prompts = [pair([],s) for group in TRAIN for examples in group for s in examples]
    prompts += [pair([],s) for _,p,q,_ in rows for s in (p,q)]
    prompts += [pair([],s) for ps in prototypes for s in ps]
    prompts += [q for ps in prototypes for q in queries(ps)]
    delta = encode(prompts)
    w = np.load(ROOT/'router.npy')
    heads = (np.load(ROOT/'profiles/heads.npy') if request
             else np.array([fit(group,delta) for group in TRAIN]))
    out.mkdir()
    if not request:
        np.save(out/'heads.npy',heads)
    records, children = [], []
    def lower(parts):
        return read(queries(route(parts,delta,w)),delta)
    for name,p,q,target in rows:
        scores = [float(delta(pair([],s))@h) for s,h in zip((p,q),heads)]
        parts = expand(*(int(v>0) for v in scores))
        actual = lower(parts)
        literal = lower(expand(target[2]//2,target[4])) if target else None
        print(name,p,q,actual,'literal',literal,'target',target)
        records.append(dict(id=name,request=[p,q],scores=scores,parts=parts,
                            actual=actual,literal=literal,target=target))
        children.append(dict(id=name,g=compile_genome(actual)))
    for file,data in [('reads',records),('children',children)]:
        (out/(file+'.json')).write_text(json.dumps(data,indent=1))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    cli.add_argument('--describe',nargs=2,metavar=('POLICY','GROWTH'))
    args = cli.parse_args()
    main(args.out,args.describe)
