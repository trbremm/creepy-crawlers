"""Disjoint histories. Only the environment knows the hidden orientation."""
from collections import Counter
import json
import random

from mendel.branch_field import grow_resonance, resonance
from .branch_school import PATHS, train

DEST = PATHS.parents[1]/'pandora/results/valves/resonance.json'


def fixture(row):
    rng = random.Random(471000+row['seed'])
    net = grow_resonance(resonance(),row['ports'])
    train(row,net.field)
    net.mature()
    ports = [[p for p,v in net.contacts.items() if v==(i,)] for i in range(4)]
    if not all(ports):
        return net,None,None,None,None
    sites = [rng.choice(group) for group in ports]
    rng.shuffle(sites)
    left,right = [rng.sample([-1,1]*4,8) for _ in range(2)]
    flip = set(rng.sample(range(7),4))
    foil = [-s if k in flip else s for k,s in enumerate(right)]
    return net,sites,left,right,foil


def give(net, site, question, target):
    answer,_ = net.respond(site,question)
    net.consequence(answer*target)


def assay(row):
    base,sites,left,right,foil = fixture(row)
    if not sites:
        return dict(seed=row['seed'],excluded='missing single-inlet contact')
    a,b,c,d = sites
    out = {}
    for noise in (0.,.15):
        for orientation in (-1,1):
            rng = random.Random(811000+row['seed'])
            history = [(a,i,s) for i,s in enumerate(left)]
            history += [(b,i,s) for i,s in enumerate(left+right)]
            history += [(c,i,s*orientation) for i,s in enumerate(right,8)]
            history += [(d,i,s*orientation) for i,s in enumerate(foil,8)]
            history = [(p,i,-s if rng.random()<noise else s) for p,i,s in history]
            rng.shuffle(history)
            perm = rng.sample(range(8),8) + rng.sample(range(8,16),8)
            for mode in ('intact','shuffle','cut'):
                net = grow_resonance(resonance(),row['ports'])
                net.field = base.field
                net.mature()
                for p,i,s in history:
                    if mode=='cut' and p==b:
                        continue
                    give(net,p,perm[i] if p==b and mode=='shuffle' else i,s)
                # Independent two-link reference from observed signed outcomes.
                def agreement(p,q):
                    return sum(net.memory[p,k][0]*net.memory[q,k][0] for k in range(16)
                               if (p,k) in net.memory and (q,k) in net.memory)
                product = agreement(a,b)*agreement(b,c)
                for novel in (-1,1):
                    give(net,a,16,novel)
                    for depth in (1,2,3):
                        net.card['rounds'] = depth
                        reply = net.infer(16)
                        v,w = reply.get(c,0.),reply.get(d,0.)
                        target = novel*orientation
                        key = f'{noise}/{mode}/{depth}'
                        count = out.setdefault(key,Counter())
                        count.update(n=1,right=int(v*target>0),silent=int(v==0),
                                     stronger=int(abs(v)>abs(w)),foil=int(w!=0),
                                     same_as_product=int((v>0)-(v<0)==novel*((product>0)-(product<0))))
                    del net.memory[a,16]
    return dict(seed=row['seed'],sites=sites,arms=out)


def report(rows):
    print('ineligible', [r['seed'] for r in rows if 'excluded' in r])
    rows = [r for r in rows if 'arms' in r]
    for k in rows[0]['arms']:
        print(k,dict(sum((Counter(r['arms'][k]) for r in rows),Counter())))


if __name__ == '__main__':
    rows = [assay(row) for row in json.loads(PATHS.read_bytes())]
    DEST.write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf8')
    report(rows)
