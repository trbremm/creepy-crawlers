"""Small causal language hive. All training material is generated here."""
import argparse
import copy
import json
import math
from pathlib import Path

import torch
from torch import nn
import torch.nn.functional as F

ROOT = Path(__file__).parent
NAMES = 'fern moss ivy ash oak pine elm reed'.split()
COLORS = 'red blue gold green pink grey plum white'.split()
VOCAB = ['^', 'holds', '.', 'first', 'last', ':'] + NAMES + COLORS
GENOME = dict(bud=dict(heads=4, width=8, stride=3., spread=2.5),
              copy=['first', 'last'], dock=[1, 4, 14], fire=14)


def encode(text):
    return [VOCAB.index(w) for w in text.split()]


def examples(offsets, role):
    pairs = [(n, (n+d)%8) for n in range(8) for d in offsets]
    rows = []
    for i, a in pairs:
        for j, b in pairs:
            if i == j or a == b:
                continue
            left, right = (NAMES[i], COLORS[a]), (NAMES[j], COLORS[b])
            name, color = left if role == 'first' else right
            rows.append(encode(f'^ {left[0]} holds {left[1]} . {right[0]} holds {right[1]} . {role} : {name} {color} .'))
    return torch.tensor(rows)


class Bud(nn.Module):
    """Replicate a head along the lag axis. Each learns its own content scores."""
    def __init__(self, genome):
        super().__init__()
        b = genome['bud']
        h, w, length = b['heads'], b['width'], genome['fire']
        self.h, self.w = h, w
        d = h*w
        self.word = nn.Embedding(len(VOCAB), d)
        self.position = nn.Parameter(torch.randn(length, d)*.25)
        self.qkv = nn.Linear(d, 3*d)
        self.mix = nn.Linear(d, d)
        self.norm = nn.LayerNorm(d)
        self.ff = nn.Sequential(nn.Linear(d, d*2), nn.GELU(), nn.Linear(d*2, d))
        self.emit = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, len(VOCAB)))
        t = torch.arange(length)
        lag = t[:, None] - t[None, :]
        centers = torch.arange(h)[:, None, None]*b['stride']
        bias = -.5*((lag-centers)/b['spread']).square()
        self.register_buffer('bias', bias.masked_fill(lag < 0, -torch.inf), persistent=False)

    def forward(self, tokens):
        n, t = tokens.shape
        x = self.word(tokens) + self.position[:t]
        q, k, v = self.qkv(x).view(n,t,3,self.h,self.w).permute(2,0,3,1,4)
        scores = q @ k.transpose(-2,-1) / math.sqrt(self.w)
        y = (scores+self.bias[:, :t, :t]).softmax(-1) @ v
        z = x + self.mix(y.transpose(1,2).reshape(n,t,-1))
        return self.emit(z + self.ff(self.norm(z)))


def loss(logits, data):
    return F.cross_entropy(logits.flatten(0,1), data[:, 1:].reshape(-1))


def school(model, data, steps):
    opt = torch.optim.AdamW(model.parameters(), lr=.008)
    for _ in range(steps):
        x = data[torch.randint(len(data), (48,))]
        cost = loss(model(x[:, :-1]), x)
        opt.zero_grad()
        cost.backward()
        opt.step()
    return model.requires_grad_(False)


class Join(nn.Module):
    """One shared scalar per token type. No vocabulary-sized answer channel."""
    def __init__(self, reach):
        super().__init__()
        self.reach = reach
        self.signal = nn.Embedding(len(VOCAB), 1)
        nn.init.zeros_(self.signal.weight)

    def share(self, x):
        s = self.signal(x)
        prefix = s.cumsum(1)
        history = F.pad(prefix, (0,0,self.reach,0))[:, :x.size(1)]
        return (prefix-history).sigmoid()

    def forward(self, x, left, right):
        return torch.lerp(left, right, self.share(x))


def dock(branches, data, reach):
    gate = Join(reach)
    opt = torch.optim.Adam(gate.parameters(), lr=.15)
    batches = data[torch.randint(len(data), (100,64))]
    x = batches.flatten(0,1)[:, :-1]
    with torch.no_grad():
        a, b = [m(x).reshape(100,64,x.size(1),-1) for m in branches]
    for batch, u, v in zip(batches,a,b):
        cost = loss(gate(batch[:, :-1],u,v), batch)
        opt.zero_grad()
        cost.backward()
        opt.step()
    return gate.requires_grad_(False)


@torch.no_grad()
def complete(branches, gate, prompt, swap=None, count=2):
    x = prompt.clone()
    for _ in range(count):
        outputs = []
        for i, branch in enumerate(branches):
            view = x
            if i == swap:
                view = x.clone()
                # Intervene on one source alone. The generated prefix stays shared.
                col = (3,7)[i]
                start = VOCAB.index(COLORS[0])
                view[:,col] = start + (view[:,col]-start+1)%len(COLORS)
            outputs.append(branch(view))
        logits = gate(x,*outputs) if gate is not None else outputs[0]
        x = torch.cat([x,logits[:, -1].argmax(-1, keepdim=True)],1)
    return x[:, prompt.size(1):]


def evaluate(stem, branches, gate, blank, genome):
    tests = [examples([6,7],r) for r in genome['copy']]
    def measure(models, join=None, swap=None):
        out = []
        for i, rows in enumerate(tests):
            target = rows[:,11:13].clone()
            if i == swap:
                target[:,1] = 14 + (target[:,1]-14+1)%8
            pred = complete(models,join,rows[:,:11],swap)
            out.append(int((pred==target).all(1).sum()))
        return out
    a,b = branches
    return dict(per_task=len(tests[0]), graft=measure(branches,gate),
                first_only=measure([a]), last_only=measure([b]),
                reset_first=measure([stem,b],gate), reset_last=measure([a,stem],gate),
                seed_join=measure([stem,stem],blank), equal=measure(branches,Join(gate.reach)),
                change_first=measure(branches,gate,0), change_last=measure(branches,gate,1))


def train(seed, path, spread):
    torch.manual_seed(seed)
    g = copy.deepcopy(GENOME)
    g["bud"]["spread"] = spread
    tasks = [examples(range(5),r) for r in g['copy']]
    mixed = torch.cat(tasks)
    valid = torch.cat([examples([5],r) for r in g['copy']])
    stem = school(Bud(g),mixed[:,:11],70)
    branches = []
    for task in tasks:
        child = copy.deepcopy(stem).requires_grad_(True)
        child.word.requires_grad_(False)
        branches.append(school(child,task,240))
    # Match sampling across alternative docking windows.
    gates, costs = [], []
    for reach in g['dock']:
        torch.manual_seed(1000+seed)
        gate = dock(branches,mixed,reach)
        gates.append(gate)
        x = valid[:,:-1]
        costs.append(float(loss(gate(x,*(m(x) for m in branches)),valid)))
    gate = gates[costs.index(min(costs))]
    g['reach'] = gate.reach
    torch.manual_seed(1000+seed)
    blank = dock([stem,stem],mixed,gate.reach)
    result = dict(seed=seed, genome=g, train_per_task=len(tasks[0]), valid=len(valid),
                  validation_nats=costs, **evaluate(stem,branches,gate,blank,g))
    with (path / f'{seed}.pt').open('xb') as f:
        torch.save(dict(result=result, vocab=VOCAB, weights=[m.state_dict() for m in
                        [stem,*branches,gate,blank]]), f)
    print(result, flush=True)
    return result


def load(path, seed):
    data = torch.load(path/f'{seed}.pt',map_location='cpu',weights_only=True)
    assert data['vocab']==VOCAB
    r = data['result']
    g = r['genome']
    models = [Bud(g) for _ in range(3)] + [Join(g['reach']) for _ in range(2)]
    for m,w in zip(models,data['weights']):
        m.load_state_dict(w)
        m.requires_grad_(False)
    return r,models


if __name__ == '__main__':
    torch.set_num_threads(1)
    p = argparse.ArgumentParser()
    p.add_argument('--train',type=Path)
    p.add_argument('--path',type=Path,default=ROOT/'frozen')
    p.add_argument('--play',nargs=6,metavar=('SEED','NAME','COLOUR','NAME','COLOUR','QUERY'))
    p.add_argument("--spread",type=float,default=GENOME["bud"]["spread"])
    args = p.parse_args()
    if args.train:
        if not math.isfinite(args.spread) or args.spread <= 0:
            p.error('Spread must be finite and positive.')
        args.train.mkdir()
        results = [train(s,args.train,args.spread) for s in (11,29,47)]
        (args.train/'scores.json').write_text(json.dumps(results,indent=2)+'\n')
    elif args.play:
        seed,n,c,m,d,query = args.play
        if (seed not in ('11','29','47') or n not in NAMES or m not in NAMES
                or c not in COLORS or d not in COLORS or query not in GENOME['copy']):
            p.error(f'Use seed 11, 29 or 47, names {NAMES}, colours {COLORS}, and first or last.')
        _,(_,a,b,gate,_) = load(args.path,int(seed))
        text = f'^ {n} holds {c} . {m} holds {d} . {query} :'
        prompt = torch.tensor([encode(text)])
        print(text)
        for label,models,j in [('first',[a],None),('last',[b],None),('graft',[a,b],gate)]:
            reply = complete(models,j,prompt,count=3)
            print(label, ' '.join(VOCAB[k] for k in reply[0]))
        shares = gate.share(torch.cat([prompt,reply[:,:1]],1))[0,-2:,0]
        print('Last sibling share for name and colour', *(f'{x:.1%}' for x in shares))
    else:
        for r in json.loads((args.path/'scores.json').read_text()):
            saved,(stem,a,b,gate,blank) = load(args.path,r['seed'])
            assert saved==r
            observed = evaluate(stem,[a,b],gate,blank,r['genome'])
            assert all(r[k]==v for k,v in observed.items())
            print(r['seed'], observed)

