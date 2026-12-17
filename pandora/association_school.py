"""Question changes without cues. The evaluator alone sees the requested signs."""
from collections import Counter
from itertools import product,combinations
import json
import random

from mendel.branch_field import association, grow_association
from volumes.branch_field import AssociationField
from .branch_school import PATHS, train

ALL = list(product((-1,1), repeat=4))
HIDDEN = {x for x in ALL if x[0]==x[1] and x[2]==x[3]}
DEST = PATHS.parents[1]/'pandora/results/valves/association.json'


def teach(net, order, goal, replay=None):
    payments = []
    for k,x in enumerate(order):
        y,_,_ = net.respond(x)
        pulse = (1 if y == goal(x) else -1) if replay is None else replay[k]
        net.consequence(pulse)
        payments.append(pulse)
    return payments


def probe(net, goal, i, j):
    records = {}
    counts = Counter()
    for x in ALL:
        y,key,_ = net.respond(x)
        net.consequence(0)
        records[x] = y,key
        local = net.contacts[key[0]]
        counts.update(right=int(y==goal(x)), unseen=int(x in HIDDEN and y==goal(x)),
                      single=int(local==(i,)), pair=int(set(local)=={i,j}),
                      width=len(local))
    counts['keys'] = len({k for _,k in records.values()})
    for x,z in combinations(ALL,2):
        a,b = records[x],records[z]
        dist = sum(l!=r for l,r in zip(x,z))
        if dist == 1:
            k = 'old' if x[i]!=z[i] else 'new' if x[j]!=z[j] else 'other'
            counts[k+'_split'] += int(a[1]!=b[1])
            counts[k+'_flip'] += int(a[0]!=b[0])
        if x[i]!=z[i] and x[j]!=z[j] and dist==2:
            counts['double_same_key'] += int(a[1]==b[1])
            counts['double_same_reply'] += int(a[0]==b[0])
    return dict(counts)


def assay(row):
    rng = random.Random(row['seed']+170000)
    i,j = rng.sample(range(4),2)
    original = lambda x: x[i]
    revised = lambda x: x[i]*x[j]
    net = grow_association(association(),row['ports'])
    train(row,net.field)
    net.mature()
    supports = set(net.contacts.values())
    kind = ('pair' if tuple(sorted((i,j))) in supports else
            'larger' if any({i,j} <= set(s) for s in supports) else 'apart')
    def block():
        deck = [x for x in ALL if x not in HIDDEN]
        return [x for _ in range(12) for x in rng.sample(deck,len(deck))]

    teach(net,block(),original)
    arms = dict(first=probe(net,original,i,j),frozen=probe(net,revised,i,j))
    sham = AssociationField.restore(net.checkpoint())
    order = block()
    payments = teach(net,order,revised)
    arms['changed'] = probe(net,revised,i,j)
    rng.shuffle(payments)
    teach(sham,order,revised,payments)
    arms['shuffled'] = probe(sham,revised,i,j)
    teach(net,block(),original)
    arms['again'] = probe(net,original,i,j)
    return dict(seed=row['seed'],inlets=[i,j],kind=kind,sites=len(net.contacts),arms=arms)


def report(rows):
    for group in ('pair','larger','apart','all'):
        sub = [r for r in rows if group=='all' or r['kind']==group]
        print(group,len(sub))
        for arm in rows[0]['arms']:
            c = sum((Counter(r['arms'][arm]) for r in sub),Counter())
            print(arm,*(c[k] for k in ('right','unseen','single','pair','keys','new_split',
                                       'new_flip','other_split','double_same_key','double_same_reply')))


if __name__ == '__main__':
    rows = [assay(row) for row in json.loads(PATHS.read_bytes())]
    DEST.write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf8')
    report(rows)
