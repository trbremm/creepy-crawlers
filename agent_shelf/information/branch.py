"""A two-stage radial volume. Each reply selects a complete continuation."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import hive_reference as d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEEDS = (11, 29, 47)
CUBE = np.array(list(product(range(2), repeat=3)))
GENOME = (2, 3, 4, 0, 1, 0, 1)  # fixed in #105
PATCHES = np.diag([.45, 1.45, 2.45])
CENTRES = np.arange(7)*.5


def links(rng, density, jitter=.05):
    n = round(8*density)
    fields = PATCHES[:, None] + rng.normal(0, jitter, (3, n, 3))
    cells = rng.normal(0, jitter, (n, 3))
    dist = np.linalg.norm(cells[:, None, None] - fields, axis=-1)
    return np.exp(-((dist[..., None]-CENTRES)/.42)**2).mean(axis=2)


def train(seed, targets=None):
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    x = torch.Tensor(2*CUBE-1)
    y = torch.Tensor([b if r else a for r,a,b in CUBE] if targets is None else targets)
    p = {k:torch.randn(*shape).requires_grad_() for k,shape in
         dict(curves=(7,8), bias=(8,), read=(8,)).items()}
    opt = torch.optim.Adam(p.values(), lr=.035)
    for step in range(500):
        basis = torch.Tensor(links(rng, rng.choice([.5, 1, 2, 3])))
        h = torch.tanh(x @ (basis @ p['curves']) + p['bias'])
        loss = torch.nn.functional.binary_cross_entropy_with_logits(
            h.mean(0) @ p['read'], y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return p


def volume(p, basis):
    weights = basis @ p['curves']
    def route(reply, left, right):
        # Three binary lanes per codon. No reply-dependent indexing.
        a,b = np.array([left,right])
        shifts = np.arange(3)
        x = np.stack([np.full((len(a),3),int(reply)),
                      (a[:,None] >> shifts)&1, (b[:,None] >> shifts)&1], -1)
        h = np.tanh((2*x.reshape(-1,3)-1) @ weights + p['bias'])
        logits = h.mean(0) @ p['read']
        return tuple(((logits.reshape(-1,3)>0) << shifts).sum(1).tolist())
    return route


def converse(g, names, ask, route):
    # Repack the fixed breadth-first genome as two adjacent branches.
    tree = (g[0],g[1],g[3],g[4],g[2],g[5],g[6])
    history = []
    while tree[0] >= 2:
        message = 'read ' + names[tree[0]-2]
        answer = ask(message)
        history.append((message, answer))
        mid = (len(tree)+1)//2
        tree = route(answer, tree[1:mid], tree[mid:])
    return history, d.ACTIONS[tree[0]]


def deployment():
    return links(np.random.default_rng(106), 1)


def export(p, rows):
    # Compile only the distance kernels. Both nonlinear passes run in the toy.
    bank = {}
    for names,lines,b,r in rows:
        if names == lines and names[0] in ('copper','bell'):
            bank.setdefault(' '.join(names), {})[''.join(map(str,b))] = r
    data = dict(weights=(deployment() @ p['curves']).tolist(),
                bias=p['bias'].tolist(), read=p['read'].tolist(), bank=bank)
    (ROOT/'docs/volume/branch.js').write_text('const branch = '+json.dumps(data)+';\n')


def test(p, rows):
    rng = np.random.default_rng(10699)
    errors = {}
    for density in (.5,1,1.5,2,3):
        wrong = 0
        for _ in range(100):
            f = volume(p,links(rng,density))
            for r,a,b in CUBE:
                wrong += int(f(r,[a],[b])[0] != (a,b)[r])
        errors[str(density)] = wrong
    f = volume(p,deployment())
    misses = dict(sequence=0, mailbox=0, archive=0)
    for g in d.GENOMES:
        for pair in product('01',repeat=2):
            def replies():
                answers = iter(pair)
                return lambda _: next(answers)
            misses['sequence'] += converse(g,d.ROLES,replies(),f) != d.converse(g,d.ROLES,replies())
        for bits in d.organ.CUBE:
            ask = dict(zip(('read '+s for s in d.ROLES),map(str,bits))).__getitem__
            misses['mailbox'] += converse(g,d.ROLES,ask,f) != d.converse(g,d.ROLES,ask)
    correct = inverted = changed = 0
    for names,_,bits,r in rows:
        ask = dict(zip(('read '+s for s in names),map(str,r))).__getitem__
        actual = converse(GENOME,names,ask,f)
        misses['archive'] += actual != d.converse(GENOME,names,ask)
        def flip(reply,a,b):
            return f(int(reply) ^ int(len(a)==3),a,b)
        control = converse(GENOME,names,ask,flip)
        changed += actual[0][1][0] != control[0][1][0]
        correct += actual[1] == d.ACTIONS[d.target(bits)]
        inverted += control[1] == d.ACTIONS[d.target(bits)]
    return dict(errors_per_800=errors, mismatches=misses, correct=correct,
                inverted=inverted, changed_question=changed, n=len(rows))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train',action='store_true')
    parser.add_argument('--trace',nargs=4,metavar=('INDEX','LEFT','RIGHT','BITS'))
    parser.add_argument('--export',action='store_true')
    args = parser.parse_args()
    sys.path.insert(0,str(ROOT/'library'))
    import lib
    for seed in SEEDS:
        name = f'hive_branch_s{seed}'
        if args.train:
            lib.save(name, train(seed), dict(kind='radial',job='branch',seed=seed,
                     port='reply, left, right signed bits to sign after one pass',
                     school=dict(script='agent_shelf/information/branch.py --train',
                                 steps=500,density=[.5,1,2,3],jitter=.05),ready=False))
    rows = list(d.cases(d.doubt.ROOT,d.doubt.GROUPS))
    assert len(rows)==768
    for seed in SEEDS:
        name = f'hive_branch_s{seed}'
        part = lib.load(name)
        p = {k:v.numpy().astype(float) for k,v in part.items()}
        if args.trace:
            f = volume(p,deployment())
            for names,lines,b,r in rows:
                if names==lines==tuple(args.trace[:3]) and ''.join(map(str,b))==args.trace[3]:
                    ask = dict(zip(('read '+s for s in names),map(str,r))).__getitem__
                    print(converse(GENOME,names,ask,f))
                    return
            parser.error('Use a doubt.GROUPS triple and three bits')
        scores = test(p, rows)
        print(seed,scores,flush=True)
        meta = lib.meta(name)
        if args.train:
            meta.pop('name')
            meta.update(scores=scores,ready=not any(scores['mismatches'].values())
                        and not any(scores['errors_per_800'].values()) and scores['changed_question']==768)
            lib.save(name,part,meta)
        else:
            assert scores == meta['scores']
        if args.export and seed == SEEDS[0] and lib.meta(name)['ready']:
            export(p,rows)
        if not lib.meta(name)['ready']:
            raise RuntimeError(name)


if __name__ == '__main__':
    main()
