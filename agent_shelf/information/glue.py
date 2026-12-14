"""Translate two English clauses into a digital crawler. Run with the dish Python."""
import argparse
import json
import sys
from itertools import product
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from portrait import HOME, pair, encode, compile_genome
from portrait_profile import TRAIN, TEST, SIZE
sys.path.insert(0,str(HOME.parent/'sprout'))
from sprout import Bud

ROOT = HOME/'glue134'
SEEDS = (11,29,47)
POLICY = [(0,1),(1,0),(0,0),(1,1)]
GROWTH = [(0,0,0,0),(1,1,1,1),(0,0,0,1),(1,1,1,0)]
BEHAVIOR = list(zip(*TRAIN[0])) + [
    ('It seeks both food and hunters','A creature attracted to food and predators','It approaches everything'),
    ('It fears both food and hunters','A creature repelled by food and predators','It avoids everything')]
BODY = list(zip(*TRAIN[1])) + [
    ('A compact body with strong firing','Small and intense','Its nerves grow close together and fire strongly'),
    ('An expansive body with weak firing','Large and subdued','Its nerves spread far apart and fire weakly')]
NEW = ['It pursues food but flees predators','It pursues predators but flees food',
       'It pursues both predators and food','It flees both predators and food']
SHAPE = ['Densely packed nerves with faint signals','Widely spaced nerves with strong signals',
         'Densely packed nerves with strong signals','Widely spaced nerves with faint signals']


def dataset():
    rows = []
    def add(split,p,g,a,b,orders=(0,1)):
        for order in orders:
            rows.append(dict(split=split,policy=p,growth=g,order=order,
                             text=[b,a] if order else [a,b],bits=POLICY[p]+GROWTH[g]))
    for p,g in product(range(4),repeat=2):
        for a,b in product(BEHAVIOR[p],BODY[g]):
            add('held' if g==(p+1)%4 else 'school',p,g,a,b)
        add('fresh',p,g,NEW[p],SHAPE[g])
    for words,p,g in product(TEST,range(2),range(2)):
        add('old',p,g,words[p],SIZE[g],(0,))
    return rows


def features(texts):
    delta = encode([pair([],t) for t in texts])
    return torch.tensor(np.stack([delta(pair([],t)) for t in texts]),dtype=torch.float32)


class Prefix(nn.Module):
    """IDs 0/1 are genes, 2 starts the reply, 3+ index frozen sentence vectors."""
    def __init__(self, bank):
        super().__init__()
        self.register_buffer('bank',bank,persistent=False)
        self.project = nn.Linear(bank.shape[1],32)
        self.token = nn.Embedding(3,32)

    def forward(self,ids):
        return torch.cat((self.project(self.bank[ids[:,:2]-3]),self.token(ids[:,2:])),1)


def model(bank):
    net = Bud(dict(bud=dict(heads=4,width=8,stride=2.,spread=3.),fire=8))
    net.word = Prefix(bank)
    net.emit[-1] = nn.Linear(32,2)
    return net


def fit(bank,x,y,seed):
    torch.manual_seed(seed)
    net = model(bank)
    opt = torch.optim.AdamW(net.parameters(),lr=.004)
    for _ in range(300):
        i = torch.randint(len(y),(48,))
        logits = net(torch.cat([x[i],y[i,:-1]],1))[:,2:]
        loss = F.cross_entropy(logits.reshape(-1,2),y[i].flatten())
        opt.zero_grad()
        loss.backward()
        opt.step()
    return net.eval()


@torch.no_grad()
def generate(net,x):
    for _ in range(6):
        x = torch.cat([x,net(x)[:,-1].argmax(1,keepdim=True)],1)
    return x[:,3:]


def ridge(z,y,school,test=None):
    z = z.double().flatten(1)
    mean = z[school].mean(0)
    z = z-mean
    a = z[school]
    v = y[school].double()*2-1
    w = torch.linalg.solve(a@a.T+.001*torch.eye(len(a)),v-v.mean(0))
    query = z if test is None else test.double().flatten(1)-mean
    return (query@a.T@w+v.mean(0)>0).long()


def code(bits):
    a,b,*growth = bits
    return [0,1,2*a,2*b,*growth]


def export(out,rows,methods):
    genomes = {}
    children, reads = [], []
    for label,values in methods.items():
        for i,(r,bits) in enumerate(zip(rows,values.tolist())):
            if r['split']=='school':
                continue
            actual = code(bits)
            name = f"{label}-{r['split']}-{i}"
            key = tuple(actual)
            if key not in genomes:
                genomes[key] = compile_genome(actual)
            reads.append(dict(id=name,method=label,**r,target=code(r['bits']),actual=actual))
            children.append(dict(id=name,g=genomes[key]))
    (out/'reads.json').write_text(json.dumps(reads))
    (out/'children.json').write_text(json.dumps(children))


def report(rows,methods,y):
    for label,pred in methods.items():
        print(label)
        for split in ('school','held','fresh','old'):
            idx = [i for i,r in enumerate(rows) if r['split']==split]
            good = pred==y
            exact = good.all(1)
            by_order = [sum(int(exact[i]) for i in idx if rows[i]['order']==o) for o in (0,1)]
            print(split,len(idx),by_order,'policy',int(good[idx,:2].all(1).sum()),
                  'growth',int(good[idx,2:].all(1).sum()))
        pairs = [[i for i,r in enumerate(rows) if r['split']=='fresh' and r['policy']<2
                  and r['growth']==g and r['order']==o] for g,o in product(range(4),range(2))]
        print('both exact',sum(int(exact[p].all()) for p in pairs),
              'correct reversal, unchanged growth',sum(int(good[p,:2].all() and
              torch.equal(pred[p[0],2:],pred[p[1],2:])) for p in pairs))


def run(out,replay):
    rows = dataset()
    texts = sorted({t for r in rows for t in r['text']})
    if replay:
        cache = torch.load(out/'cache.pt',weights_only=True)
        assert cache['texts']==texts
        bank = cache['bank']
    else:
        out.mkdir()
        bank = features(texts)
        torch.save(dict(texts=texts,bank=bank),out/'cache.pt')
    ids = torch.tensor([[texts.index(t) for t in r['text']] for r in rows])
    x = torch.cat((ids+3,torch.full((len(ids),1),2)),1)
    y = torch.tensor([r['bits'] for r in rows])
    school = torch.tensor([r['split']=='school' for r in rows])
    ordered = torch.stack([z.flip(0) if r['order'] else z for z,r in zip(ids,rows)])
    methods = dict(ridge=ridge(bank[ids],y,school),oracle=ridge(bank[ordered],y,school))
    for seed in SEEDS:
        path = out/f'glue{seed}.pt'
        if replay:
            net = model(bank)
            net.load_state_dict(torch.load(path,weights_only=True))
        else:
            net = fit(bank,x[school],y[school],seed)
            torch.save(net.state_dict(),path)
        methods[str(seed)] = generate(net,x)
    report(rows,methods,y)
    if not replay:
        export(out,rows,methods)
    else:
        saved = json.loads((out/'reads.json').read_text())
        for row in saved:
            key,_,i = row['id'].split('-')
            assert row['actual']==code(methods[key][int(i)].tolist())


def write(out,parts):
    bank = features(parts)
    cache = torch.load(ROOT/'cache.pt',weights_only=True)
    school = [r for r in dataset() if r['split']=='school']
    ids = torch.tensor([[cache['texts'].index(t) for t in r['text']] for r in school])
    y = torch.tensor([r['bits'] for r in school])
    baseline = ridge(cache['bank'][ids],y,slice(None),bank[None])[0].tolist()
    children = []
    for seed in ('ridge',*SEEDS):
        bits = baseline
        if seed != 'ridge':
            net = model(bank)
            net.load_state_dict(torch.load(ROOT/f'glue{seed}.pt',weights_only=True))
            bits = generate(net,torch.tensor([[3,4,2]]))[0].tolist()
        actual = code(bits)
        print(seed, 'food', ('toward','away')[bits[0]], 'hunter', ('toward','away')[bits[1]],
              'stride, copy, reach, gain', bits[2:])
        children.append(dict(id=str(seed),text=parts,actual=actual,g=compile_genome(actual)))
    with out.open('x') as f:
        json.dump(children,f,indent=1)


if __name__=='__main__':
    torch.set_num_threads(1)
    cli = argparse.ArgumentParser(description=__doc__)
    opt = cli.add_mutually_exclusive_group(required=True)
    opt.add_argument('--train',type=Path)
    opt.add_argument('--replay',type=Path)
    opt.add_argument('--write',type=Path)
    cli.add_argument('parts',nargs='*')
    args = cli.parse_args()
    if args.write:
        if len(args.parts)!=2:
            cli.error('Supply two quoted clauses, one for behavior and one for growth')
        write(args.write,args.parts)
    else:
        run(args.train or args.replay,bool(args.replay))
