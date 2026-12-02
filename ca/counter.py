"""A 'feature school': train a volume to report each cell's own state and live-neighbour count (18 classes),
then freeze it and train only a small read-out per rule. Compare with frozen Life features under the same read-out."""
import sys, json, numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from ca import Vol, boards, RULES
torch.set_num_threads(1)

def feats(m, s):
    B, H = s.shape[0], s.shape[1]; x = s.new_zeros(B, m.D, H, H); K = m.K * m.band
    for _ in range(m.T):
        pre = Fn.conv2d(Fn.pad(x, (1, 1, 1, 1), mode='circular'), K); pre[:, 0] += m.win * (2 * s - 1); x = torch.tanh(pre + m.b)
    return x  # (B,D,H,W)

def counts(X): return sum(np.roll(np.roll(X, i, 1), j, 2) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))

def train_counter(seed, steps=4000):
    torch.manual_seed(seed); m = Vol('tied', 16); head = nn.Conv2d(m.D, 18, 1)
    opt = torch.optim.Adam(list(m.parameters()) + list(head.parameters()), 3e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, _ = boards(rng, 64, 16, 'life'); y = torch.tensor(X * 9 + counts(X), dtype=torch.long)
        loss = Fn.cross_entropy(head(feats(m, torch.tensor(X, dtype=torch.float32))), y)
        opt.zero_grad(); loss.backward(); opt.step()
    X, _ = boards(np.random.default_rng(9), 256, 16, 'life'); y = X * 9 + counts(X)
    with torch.no_grad(): acc = float((head(feats(m, torch.tensor(X, dtype=torch.float32))).argmax(1).numpy() == y).mean())
    return m, acc

def readout(m, rule, seed, steps=3000):
    """Frozen volume; per-cell read-out = small MLP (8 -> 32 -> 1) on the column."""
    torch.manual_seed(seed); r = nn.Sequential(nn.Conv2d(m.D, 32, 1), nn.Tanh(), nn.Conv2d(32, 1, 1))
    opt = torch.optim.Adam(r.parameters(), 3e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, Y = boards(rng, 64, 16, rule)
        with torch.no_grad(): F = feats(m, torch.tensor(X, dtype=torch.float32))
        loss = Fn.binary_cross_entropy_with_logits(r(F)[:, 0], torch.tensor(Y, dtype=torch.float32))
        opt.zero_grad(); loss.backward(); opt.step()
    X, Y = boards(np.random.default_rng(999), 512, 16, rule)
    with torch.no_grad(): P = (r(feats(m, torch.tensor(X, dtype=torch.float32)))[:, 0] > 0).numpy()
    return float((P != Y).mean()), float((P == Y).all((1, 2)).mean())

if __name__ == '__main__':
    src = sys.argv[1]; out = {}
    if src == 'counter':
        m, acc = train_counter(0); out['counter_acc'] = acc; torch.save(m.state_dict(), 'runs/counter_0.pt')
    elif src == 'life':
        m = Vol('tied', 16); m.load_state_dict(torch.load('runs/tied_life_1_None.pt'))
    else:
        torch.manual_seed(5); m = Vol('tied', 16)
    for p in m.parameters(): p.requires_grad_(False)
    for rule in ['life', 'highlife', 'daynight', 'seeds']:
        out[rule] = [readout(m, rule, s) for s in (0, 1)]
    print(json.dumps(dict(src=src, **out)), flush=True)
