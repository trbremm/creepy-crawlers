"""python -m transformer_shelf.fringe_growth [--train]"""
import argparse
from collections import defaultdict
from copy import deepcopy
from functools import lru_cache
from itertools import combinations, product
import json
from math import pi
from pathlib import Path
import random

import numpy as np
import torch
from torch import nn
from agent_shelf.sprout.sprout import Bud, GENOME
from volumes.memory_classes import refine, distinguish

ROOT = Path(__file__).with_name("fringe141")
SEEDS = (11, 29, 47)
COSTS = (.5, 2.5)
# A local observation is two signed differences and an examiner bit.
TOKENS = torch.tensor([[a+4,b+4,9+c] for c in range(2)
                       for a,b in product(range(-4,5), repeat=2)] +
                      [[11,11,12],[11,11,13],[11,11,14]])


@lru_cache(None)
def ring(n):
    return tuple(combinations(range(n), 2))


@lru_cache(None)
def wave(n, k):
    x = 2*pi*(np.arange(n)+.5)/n
    z = np.exp(1j*(16+k)*x)*np.exp(-1j*16*x)
    v = z[np.array(ring(n))].sum(1)
    # Stabilize exact half-integers before ties-to-even quantization.
    return np.rint(np.round(np.stack((v.real,v.imag),1), 10)).astype(int)


def packet(n, genes):
    return [tuple(tuple(wave(n,k)[i]) for k in genes) for i in range(len(ring(n)))]


@lru_cache(None)
def exam(n, needs):
    edges = {p:{q:(int(q in p),p) for q in needs} for p in ring(n)}
    return edges, refine(edges)


def conflicts(n, genes, needs):
    edges, classes = exam(n, needs)
    buckets = defaultdict(list)
    for i, key in enumerate(packet(n,genes)):
        buckets[key].append(i)
    pairs = [(i,j) for group in buckets.values() for i,j in combinations(group,2)]
    required = [int(classes[ring(n)[i]] != classes[ring(n)[j]]) for i,j in pairs]
    return pairs, required


def proposals(n, genes, needs, limit):
    pairs, required = conflicts(n,genes,needs)
    options = [0]+[k for k in range(1,limit+1) if k not in genes]
    h = np.zeros((len(options),len(TOKENS)), dtype=np.float32)
    h[0,-1] = 1
    if pairs:
        i,j = np.array(pairs).T
        labels = 81*np.array(required)
        for t,k in enumerate(options[1:], 1):
            delta = wave(n,k)[i]-wave(n,k)[j]
            codes = labels+9*(delta[:,0]+4)+delta[:,1]+4
            h[t,:162] = np.bincount(codes,minlength=162)
    return options, h, sum(required)


def trial(n, genes, needs, limit, cost):
    opts,h,before = proposals(n,genes,needs,limit)
    h[1:,162+COSTS.index(cost)] = 1
    # Training labels and evaluation only. Re-examine the actual grown packets.
    gains = [0]+[before-sum(conflicts(n,genes+(k,),needs)[1])-cost for k in opts[1:]]
    return opts,h,before,np.array(gains)


def cases(sizes,limit):
    for n in sizes:
        for genes in [()]+[(k,) for k in range(1,limit+1)]:
            for needs in [(0,), (n//2,), (0,1), tuple(range(0,n,2)),tuple(range(n))]:
                for cost in COSTS:
                    yield n,genes,needs,limit,cost


def policy(seed):
    torch.manual_seed(seed)
    net = Bud(deepcopy(GENOME))
    net.emit[-1] = nn.Linear(32,1)
    return net


def fit(seed, rows):
    net = policy(seed)
    h = torch.tensor(np.concatenate([t[1] for t in rows]))
    y = torch.tensor(np.concatenate([t[3] for t in rows]),dtype=torch.float32)
    scale = h.sum(1).clamp(min=1)
    opt = torch.optim.AdamW(net.parameters(),lr=.004)
    for step in range(400):
        # Aggregate local Bud votes. Only whole-proposal returns supervise them.
        scores = h @ net(TOKENS)[:,-1,0]
        loss = (((scores-y)/scale)**2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    torch.save(net.state_dict(),ROOT/f"bud{seed}.pt")


def load(seed):
    net = policy(seed)
    net.load_state_dict(torch.load(ROOT/f"bud{seed}.pt",weights_only=True))
    return net.eval()(TOKENS)[:,-1,0].detach().numpy()


def select(h, votes):
    return int(np.argmax(h@votes))


def compare(rows, votes, seed):
    rng = random.Random(seed)
    totals = defaultdict(lambda:np.zeros(6))
    for options,h,before,y in rows:
        perm = list(range(1,len(options)))
        rng.shuffle(perm)
        shuffled = h[[0]+perm]
        mix = h.copy()
        mix[:,0:81], mix[:,81:162] = h[:,81:162],h[:,0:81]
        actions = dict(bud=select(h,votes), shuffled=select(shuffled,votes),
                       inverted=select(mix,votes), stop=0, random=rng.randrange(len(options)),
                       fixed=options.index(2) if 2 in options else 0,
                       oracle=int(y.argmax()))
        cost = COSTS[int(h[1,163])]
        for name,i in actions.items():
            left = before-round(y[i]+cost*(i>0))
            totals[name] += [y[i],y[i]==max(y),i>0,i>0 and y.max()==0,left,left==0]
    return {k:v.tolist() for k,v in totals.items()}


if __name__ == "__main__":
    torch.set_num_threads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train",action="store_true")
    args = parser.parse_args()
    ROOT.mkdir(exist_ok=True)
    if args.train:
        school = [trial(*c) for c in cases(range(4,10),6)]
    tests = [trial(*c) for c in cases(range(10,14),8)]
    print(len(tests), "stop optimal",sum(max(t[3])==0 for t in tests))
    report = {}
    for seed in SEEDS:
        if args.train:
            fit(seed,school)
        report[seed] = compare(tests,load(seed),seed)
        print(seed,report[seed],flush=True)
    (ROOT/"scores.json").write_text(json.dumps(report,indent=2)+"\n")
