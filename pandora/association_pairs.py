"""Swap inlet destinations within one grown board. Measure one-example transfer."""
from itertools import permutations
import argparse
import json
import random

from .association_school import ALL, HIDDEN, DEST, PATHS, association, grow_association, train
from volumes.branch_field import AssociationField


def read(net,x):
    y,key,s = net.respond(x)
    net.consequence(0)
    return y,key,y*s


def test_transfer(net,deck,wire):
    base = {x:read(net,wire(x)) for x in deck}
    counts = dict(same=0,opposite=0)
    state = net.checkpoint()
    for x in deck:
        copy = AssociationField.restore(state)
        copy.respond(wire(x))
        copy.consequence(-1)
        for label,signs in [('same',(1,1,-1,-1)),('opposite',(-1,-1,1,1))]:
            z = tuple(v*w for v,w in zip(x,signs))
            counts[label] += int(abs(read(copy,wire(z))[2]-base[z][2])>1e-12)
    return counts


def assay(row,balanced=False):
    net = grow_association(association(),row['ports'])
    train(row,net.field)
    net.mature()
    supports = [set(local) for local in net.contacts.values()]
    layout = next(((a,b,c,d) for a,b,c,d in permutations(range(4))
                   if {a,b} in supports and not any({a,c} <= s for s in supports)),None)
    if layout is None:
        return None
    a,b,c,d = layout
    rng = random.Random(80000+row['seed'])
    hidden = {x for x in ALL if x[:2]==x[2:]} if balanced else HIDDEN
    deck = [x for x in ALL if x not in hidden]
    blocks = [[x for _ in range(12) for x in rng.sample(deck,len(deck))] for _ in range(3)]
    result = dict(seed=row['seed'],layout=layout)
    for label,order in [('together',(a,b,c,d)),('apart',(a,c,b,d))]:
        # Permute wiring only. Neither arm sees the semantic input order.
        brain = AssociationField.restore(net.checkpoint())
        def wire(x):
            return tuple(x[order.index(i)] for i in range(4))
        scores = []
        for n,block in enumerate(blocks):
            def answer(x):
                return x[0]*x[1] if n==1 else x[0]
            for x in block:
                reply,_,_ = brain.respond(wire(x))
                brain.consequence(1 if reply==answer(x) else -1)
            pred = {x:read(brain,wire(x)) for x in ALL}
            scores.append(dict(right=sum(pred[x][0]==answer(x) for x in ALL),
                               unseen=sum(pred[x][0]==answer(x) for x in hidden),
                               keys=len({v[1] for v in pred.values()})))
            if label=='together' and n==1:
                result['transfer'] = test_transfer(brain,ALL,wire)
        result[label] = scores
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--balanced", action="store_true")
    balanced = parser.parse_args().balanced
    rows = [r for row in json.loads(PATHS.read_bytes()) if (r:=assay(row,balanced))]
    DEST.with_name('association-balanced.json' if balanced else 'association-pairs.json').write_text(
        '[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf8')
    print(len(rows), {k:sum(r['transfer'][k] for r in rows) for k in ('same','opposite')})
    for label in ('together','apart'):
        print(label,[[sum(r[label][j][k] for r in rows) for k in ('right','unseen','keys')]
                     for j in range(3)])
