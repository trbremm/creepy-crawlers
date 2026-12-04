"""HighLife skill school: neighbour counter first (frozen), then a HighLife read-out on top.
Usage: python hlskill.py COND SEED      COND: skill | randread
skill:    counter.train_counter (state x count, 18 classes, STEPS_C steps), frozen; read-out 8->32->1 trained STEPS_R steps
randread: random frozen volume, same read-out
Writes results/hlskill_<cond>_<seed>.json, runs/hlskill_<cond>_<seed>.pt"""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from ca import Vol, boards, evaluate, transfer
from counter import feats, train_counter, counts
from hlschool import enrich
MIX = float(os.environ.get('MIX', '0'))  # share of each batch from contrast boards (planted dead cells with KS neighbours)
KS = tuple(int(x) for x in os.environ.get('KS', '6,7,8').split(','))
CMIX = float(os.environ.get('CMIX', '0'))  # share of counter-school batches from planted boards
CKS = tuple(int(x) for x in os.environ.get('CKS', '5,6,7,8').split(','))
torch.set_num_threads(1)


EXACT = float(os.environ.get('EXACT', '0'))  # >0: train the counter in 1,000-step chunks until every class reaches this accuracy (cap STEPS_C)


@torch.no_grad()
def class_acc(m, head, X):
    y = X * 9 + counts(X); P = head(feats(m, torch.tensor(X, dtype=torch.float32))).argmax(1).numpy()
    return float((P == y).mean()), {int(c): round(float((P[y == c] == c).mean()), 4) for c in range(18) if (y == c).sum() > 20}


def train_counter_mix(seed, steps):
    """counter.train_counter, but part of each batch has dead cells planted with CKS neighbours (high counts are rare in soups).
    With EXACT: stop as soon as every state x count class reaches EXACT on a check set (256 soups + 256 planted boards,
    held apart from training); lr 3e-3, dropped to 1e-3 after 10,000 steps. Returns per-class accuracy on normal soups (dead cells 0-8)."""
    torch.manual_seed(seed); m = Vol('tied', 16); head = nn.Conv2d(m.D, 18, 1)
    opt = torch.optim.Adam(list(m.parameters()) + list(head.parameters()), 3e-3); rng = np.random.default_rng(seed)
    crng = np.random.default_rng(77); Xc = np.concatenate([boards(crng, 256, 16, 'life')[0], enrich(crng, 256, 16, 30, CKS)[0]])
    hist = []
    for it in range(steps):
        k = int(rng.binomial(64, CMIX)); X, _ = boards(rng, 64 - k, 16, 'life')
        if k: X = np.concatenate([X, enrich(rng, k, 16, 30, CKS)[0]])
        y = torch.tensor(X * 9 + counts(X), dtype=torch.long)
        loss = Fn.cross_entropy(head(feats(m, torch.tensor(X, dtype=torch.float32))), y)
        opt.zero_grad(); loss.backward(); opt.step()
        if EXACT and (it + 1) % 1000 == 0:
            a, per = class_acc(m, head, Xc); worst = min(per.values()); hist.append((it + 1, round(a, 5), worst))
            print('counter', it + 1, round(a, 5), 'worst class', worst, flush=True)
            if worst >= EXACT: break
            if it + 1 == 10000:
                for g in opt.param_groups: g['lr'] = 1e-3
    X, _ = boards(np.random.default_rng(9), 256, 16, 'life'); y = X * 9 + counts(X)
    with torch.no_grad(): P = head(feats(m, torch.tensor(X, dtype=torch.float32))).argmax(1).numpy()
    per = {int(c): round(float((P[y == c] == c).mean()), 3) for c in range(9) if (y == c).sum() > 20}
    m.counter_info = dict(steps_used=it + 1, hist=hist, check_per_class=class_acc(m, head, Xc)[1] if EXACT else None)
    return m, float((P == y).mean()), per


class Stack(nn.Module):
    def __init__(self, vol, head): super().__init__(); self.vol, self.head = vol, head
    def forward(self, s): return self.head(feats(self.vol, s))[:, 0]


@torch.no_grad()
def probe(net, Xe, Ye, ne):
    P = (net(torch.tensor(Xe, dtype=torch.float32)) > 0).numpy().astype(np.uint8); d = Xe == 0
    return dict(born6=float(P[d & (ne == 6)].mean()), born7=float(P[d & (ne == 7)].mean()) if (d & (ne == 7)).sum() else None,
                board_ok=float((P == Ye).all((1, 2)).mean()))


if __name__ == '__main__':
    cond, seed = sys.argv[1], int(sys.argv[2])
    SC, SR = int(os.environ.get('STEPS_C', '4000')), int(os.environ.get('STEPS_R', '4000'))
    if EXACT: cond = cond + f'_exact'
    if CMIX: cond = cond + f'_cmix{CMIX:g}K' + ''.join(map(str, CKS))
    if MIX: cond = cond + f'_mix{MIX:g}K' + ''.join(map(str, KS))
    t0 = time.time(); out = dict(cond=cond, seed=seed, steps_counter=SC, steps_readout=SR, mix=MIX, ks=KS)
    if cond.startswith('skill'):
        m, acc, per = train_counter_mix(seed, SC); out['counter_acc'] = acc; out['counter_acc_dead_by_count'] = per; out.update(m.counter_info)
    else:
        torch.manual_seed(seed); m = Vol('tied', 16)
    for p in m.parameters(): p.requires_grad_(False)
    torch.manual_seed(1000 + seed); head = nn.Sequential(nn.Conv2d(m.D, 32, 1), nn.Tanh(), nn.Conv2d(32, 1, 1))
    net = Stack(m, head); opt = torch.optim.Adam(head.parameters(), 3e-3)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, SR); rng = np.random.default_rng(100 + seed)
    Xe, Ye = boards(np.random.default_rng(4242), 256, 16, 'highlife'); ne = counts(Xe); curve = {}
    for it in range(SR):
        k = int(rng.binomial(64, MIX)); X, Y = boards(rng, 64 - k, 16, 'highlife')
        if k: Xb, Yb = enrich(rng, k, 16, 30, KS); X, Y = np.concatenate([X, Xb]), np.concatenate([Y, Yb])
        loss = Fn.binary_cross_entropy_with_logits(net(torch.tensor(X, dtype=torch.float32)), torch.tensor(Y, dtype=torch.float32))
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if (it + 1) % 250 == 0: curve[it + 1] = probe(net, Xe, Ye, ne); print(it + 1, curve[it + 1], flush=True)
    r = evaluate(net, 'highlife'); r['big_err'], r['big_ok'] = transfer(net, 'highlife')
    r.update(out, secs=round(time.time() - t0), born6_final=r['table'][0][6],
             exact=bool(r['table'][0][6] >= 0.9 and r['board_ok'] >= 0.9), curve=curve)
    os.makedirs('results', exist_ok=True); os.makedirs('runs', exist_ok=True)
    torch.save(net.state_dict(), f'runs/hlskill_{cond}_{seed}.pt')
    f = f'results/hlskill_{cond}_{seed}.json'
    if os.path.exists(f): f = f.replace('.json', f'_{int(time.time())}.json')
    json.dump(r, open(f, 'w'), indent=1)
    print(json.dumps({k: r.get(k) for k in ('cond', 'seed', 'counter_acc', 'born6_final', 'board_ok', 'cell_err', 'rollout_med', 'rollout_200', 'big_ok', 'exact', 'secs')}), flush=True)
