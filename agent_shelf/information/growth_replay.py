"""Frozen #106 selector and #109 reader for #110 and #112 experiment replay.

Only the original inference operations and four parameter sets are included.
These fixtures are independent of later shelf training and verification.
"""
import json
from pathlib import Path

import numpy as np
import dialogue as d

SEEDS = (11, 29, 47)
GENOME = (2, 3, 4, 0, 1, 0, 1)
PATCHES = np.diag([.45, 1.45, 2.45])
CENTRES = np.arange(7)*.5
WIDTH = 32


def load(name):
    data = json.loads(Path(__file__).with_name('growth_inputs.json').read_text())
    return {k:np.array(v,dtype=float) for k,v in data[name].items()}


def links(rng, density, jitter=.05):
    n = round(8*density)
    fields = PATCHES[:, None] + rng.normal(0, jitter, (3, n, 3))
    cells = rng.normal(0, jitter, (n, 3))
    dist = np.linalg.norm(cells[:, None, None] - fields, axis=-1)
    return np.exp(-((dist[..., None]-CENTRES)/.42)**2).mean(axis=2)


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


def deployment():
    return links(np.random.default_rng(106), 1)


def basis():
    return links(np.random.default_rng(109),1)


def cell(p, links):
    w = links @ p['curves']
    def apply(s,a,q):
        x = np.stack(np.broadcast_arrays(s,a,q),axis=-1).astype(float)
        h = np.tanh((2*x.reshape(-1,3)-1) @ w + p['bias'])
        return (h.mean(0) @ p['read'] > 0).astype(int).reshape(x.shape[:-1])
    return apply


def encode(names):
    raw = [s.encode('ascii') for s in names]
    if any(not s or len(s)>WIDTH or b'\0' in s for s in raw):
        raise ValueError('Expected 1 to 32 non-null ASCII bytes')
    return np.unpackbits(np.frombuffer(b''.join(s.ljust(WIDTH,b'\0') for s in raw),
                                       dtype=np.uint8).reshape(len(raw),WIDTH),axis=1)


def reader(compare, select):
    def read(lines, values, queries):
        # Batch axis, physical row axis, then clock. No role identifiers.
        keys = encode([k for triple in lines for k in triple]).reshape(-1,3,WIDTH*8)
        q = encode(queries)
        return read_bits(compare,select,keys,values,q)
    return read


def read_bits(compare,select,keys,values,q):
    """Entry point for a producer that already writes the four bit tapes."""
    state = np.ones(keys.shape[:2],dtype=int)
    for t in range(WIDTH*8):
        state = compare(state, keys[:,:,t], q[:,t,None])
    reply = np.zeros(len(keys),dtype=int)
    for i in range(3):
        reply = select(state[:,i],reply,values[:,i])
    return reply,state


def rows_for(groups):
    return [(names,tuple(names[i] for i in order),bits,None)
            for names in groups for order in d.turn.ORDERS for bits in d.organ.CUBE]
