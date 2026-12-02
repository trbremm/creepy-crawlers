"""Transplant what a Game of Life volume learned into networks learning other rules.
Usage: python transfer.py RULE COND SEED
COND: scratch | warm (all Life weights, all trainable) | lower4 (Life's layers 1-4 copied and frozen, layers 5-8 fresh)
      | lower4t (layers 1-4 copied, everything trainable) | readout (all Life weights frozen, only a new read-out trained)
      | randread (random frozen volume, only read-out trained)"""
import sys, os, json
import numpy as np, torch, torch.nn.functional as Fn
from ca import Vol, boards, evaluate, RULES
torch.set_num_threads(1)
SRC = 'runs/tied_life_1_None.pt'
CHECK = [250, 500, 1000, 2000, 4000]


def build(cond, seed):
    torch.manual_seed(seed); m = Vol('tied', 16)
    if cond == 'scratch' or cond == 'randread': return m, None
    src = torch.load(SRC); fresh = m.state_dict()
    if cond in ('warm', 'readout'):
        m.load_state_dict(src)
        if cond == 'readout':  # new read-out
            with torch.no_grad(): m.wo.copy_(fresh['wo']); m.bo.zero_()
        return m, None
    k = 4  # lower layers: incoming weights, biases of layers 0..k-1 and the input weight
    st = {n: v.clone() for n, v in fresh.items()}
    st['K'][:k] = src['K'][:k]; st['b'][:k] = src['b'][:k]; st['win'] = src['win']
    m.load_state_dict(st)
    mask = torch.ones_like(m.K); mask[:k] = 0
    return m, (mask if cond == 'lower4' else None)


def run(rule, cond, seed, steps=4000):
    m, kmask = build(cond, seed)
    if cond in ('readout', 'randread'): params = [m.wo, m.bo]
    elif cond == 'lower4': params = [m.K, m.b, m.wo, m.bo]
    else: params = list(m.parameters())
    opt = torch.optim.Adam(params, 3e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    rng = np.random.default_rng(100 + seed); curve = {}
    bmask = torch.ones_like(m.b); bmask[:4] = 0
    for it in range(1, steps + 1):
        X, Y = boards(rng, 64, 16, rule)
        loss = Fn.binary_cross_entropy_with_logits(m(torch.tensor(X, dtype=torch.float32)), torch.tensor(Y, dtype=torch.float32))
        opt.zero_grad(); loss.backward()
        if kmask is not None: m.K.grad *= kmask; m.b.grad *= bmask
        opt.step(); sch.step()
        if it in CHECK:
            e = evaluate(m, rule); curve[it] = dict(err=e['cell_err'], ok=e['board_ok'])
    e = evaluate(m, rule)
    return dict(rule=rule, cond=cond, seed=seed, curve=curve, table=e['table'])


if __name__ == '__main__':
    r = run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    print(json.dumps(r), flush=True)
