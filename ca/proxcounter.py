"""The neighbour-counting "feature school" (counter.py) on a volume with every link decided by position (owner, 2026-12-07: "create the
other substitutions for the currently wired volumes").   python proxcounter.py <counter|random> <seed>  -> one JSON line; runs/pd_counter_<seed>.pt
Volume: proxdepth.Prox (16 x 16 board x 16 sheets; a link's strength = sender's speaking strength x receiver's listening at that distance;
no direction told apart; 128 numbers). School: report each cell's own state and number of live neighbours (18 classes) through a read-out
on the cell's column. Then the volume is frozen and only a small read-out (16 -> 32 -> 1 per cell) is trained for each rule: life,
highlife, daynight, seeds (2 read-out seeds each), as in counter.py. `random`: the same with an untrained volume (control)."""
import sys, json, os
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from ca import boards
from counter import counts
from proxdepth import Prox, KEYS
torch.set_num_threads(1)
tt = lambda a: torch.tensor(a, dtype=torch.float32); feats = lambda m, X: m(tt(X), return_x=True)[1]


def train_counter(seed, steps=4000):
    torch.manual_seed(seed); m = Prox(16, seed); head = nn.Conv2d(16, 18, 1); opt = torch.optim.Adam(list(m.parameters()) + list(head.parameters()), 3e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, _ = boards(rng, 64, 16, 'life'); loss = Fn.cross_entropy(head(feats(m, X)), torch.tensor(X * 9 + counts(X), dtype=torch.long)); opt.zero_grad(); loss.backward(); opt.step()
    X, _ = boards(np.random.default_rng(9), 256, 16, 'life'); y = X * 9 + counts(X)
    with torch.no_grad(): pr = head(feats(m, X)).argmax(1).numpy()
    return m, float((pr == y).mean()), {int(c): round(float((pr == y)[y == c].mean()), 3) for c in range(18) if (y == c).any()}


def readout(m, rule, seed, steps=3000):
    torch.manual_seed(seed); r = nn.Sequential(nn.Conv2d(16, 32, 1), nn.Tanh(), nn.Conv2d(32, 1, 1)); opt = torch.optim.Adam(r.parameters(), 3e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, Y = boards(rng, 64, 16, rule)
        with torch.no_grad(): F = feats(m, X)
        loss = Fn.binary_cross_entropy_with_logits(r(F)[:, 0], tt(Y)); opt.zero_grad(); loss.backward(); opt.step()
    X, Y = boards(np.random.default_rng(999), 512, 16, rule)
    with torch.no_grad(): P = (r(feats(m, X))[:, 0] > 0).numpy()
    return float((P != Y).mean()), float((P == Y).all((1, 2)).mean())


if __name__ == '__main__':
    src, seed = sys.argv[1], int(sys.argv[2]); out = dict(src=src, seed=seed)
    if src == 'counter':
        m, out['counter_acc'], out['acc_per_class'] = train_counter(seed, int(os.environ.get('STEPS', '4000'))); torch.save({k: getattr(m, k).detach().clone() for k in KEYS}, f'runs/pd_counter_{seed}.pt')
    else: m = Prox(16, 100 + seed)
    for p in m.parameters(): p.requires_grad_(False)
    for rule in ['life', 'highlife', 'daynight', 'seeds']: out[rule] = [readout(m, rule, s, int(os.environ.get('RSTEPS', '3000'))) for s in (0, 1)]
    print(json.dumps(out), flush=True)
