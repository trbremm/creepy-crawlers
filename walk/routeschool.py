"""Route school: replace the hand-written spreading rule of the map sheet (mazemem.py) with one learned local rule (owner, 2026-12-06:
"Let's focus on replacing the handwritten of the map").   SEED=1 python routeschool.py  -> runs/route_<seed>.pt, results/route_<seed>.json
Sheet: N x N place cells; neighbouring cells are linked or not (given here; the wiring school will learn them). Some cells hold a goal.
Every cell runs the SAME small rule: it sees its own state (CH numbers), whether it is a goal, and its linked neighbours' messages pooled by
max and by mean; a learned gate decides how much to change. The sheet settles for K rounds. Read-out (also shared): for each linked side,
a score from the cell's own state and that neighbour's state; the bug would walk to the best side.
Target: the true shortest-route directions to the nearest goal (breadth-first search), so the answer is exact or not, as with Life.
Borrowed from what worked: one shared rule (Life); a learned gate + scoring at two settle counts + noise on the states (long addition);
max + mean pooling (flocks); train small, test unchanged on bigger sheets.
Training: 8 x 8 mazes (a random tree over the cells plus extra links, density varied), 1-3 goals, K = 16 or 24 in turn, STEPS (3000).
Tests (fresh mazes): 8 x 8, 16 x 16, 32 x 32 at K = 3N and 6N; 'right' = share of cells whose best side is a shortest-route side;
'exact' = share of mazes with every cell right; 'arrive' = share of random starts from which following the best side reaches a goal within twice the shortest route (+ 8 steps).
The hand rule (best neighbour x 0.9) is run on the same tests."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
torch.set_num_threads(1)
DEV = 'cuda' if torch.cuda.is_available() and not E('CPU') else 'cpu'
CH, HID = int(E('CH', '8')), int(E('HID', '16'))
KS, NS = [int(x) for x in E('KS', '16,24').split(',')], [int(x) for x in E('NS', '8').split(',')]   # settle counts (for an 8 x 8 sheet; scaled with the sheet's side) and sheet sides used in training
DX = ((1, 0), (-1, 0), (0, 1), (0, -1))          # sides: +x, -x, +y, -y (first array index is x)


def maze(rng, n, ngoal=None):
    """-> links [4, n, n] (1 = linked to the neighbour on that side), goals [n, n], ok [4, n, n] (side lies on a shortest route), dist [n, n]"""
    L = np.zeros((4, n, n), np.float32); seen = np.zeros((n, n), bool); s = (int(rng.integers(n)), int(rng.integers(n))); seen[s] = True; stack = [s]
    def join(a, k): b = (a[0] + DX[k][0], a[1] + DX[k][1]); L[k][a] = 1; L[k ^ 1][b] = 1
    while stack:
        a = stack[-1]; ks = [k for k in range(4) if 0 <= a[0] + DX[k][0] < n and 0 <= a[1] + DX[k][1] < n and not seen[a[0] + DX[k][0], a[1] + DX[k][1]]]
        if not ks: stack.pop(); continue
        k = ks[int(rng.integers(len(ks)))]; join(a, k); b = (a[0] + DX[k][0], a[1] + DX[k][1]); seen[b] = True; stack.append(b)
    p = rng.uniform(0, 0.6) if rng.random() < 0.8 else 1.0                                        # extra links: from a bare tree to open ground
    for x in range(n):
        for y in range(n):
            for k in (0, 2):
                if 0 <= x + DX[k][0] < n and 0 <= y + DX[k][1] < n and L[k, x, y] == 0 and rng.random() < p: join((x, y), k)
    g = np.zeros((n, n), np.float32); ng = ngoal or int(rng.integers(1, 4))
    for i in rng.permutation(n * n)[:ng]: g[i // n, i % n] = 1
    d = np.full((n, n), -1, int); todo = [tuple(c) for c in np.argwhere(g > 0)]
    for c in todo: d[c] = 0
    for a in todo:
        for k in range(4):
            if L[k][a]:
                b = (a[0] + DX[k][0], a[1] + DX[k][1])
                if d[b] < 0: d[b] = d[a] + 1; todo.append(b)
    ok = np.zeros((4, n, n), np.float32)
    for k in range(4):
        nb = np.full((n, n), 10 ** 9); sl = [slice(None), slice(None)]
        if k == 0: nb[:-1] = d[1:]
        if k == 1: nb[1:] = d[:-1]
        if k == 2: nb[:, :-1] = d[:, 1:]
        if k == 3: nb[:, 1:] = d[:, :-1]
        ok[k] = (L[k] > 0) & (nb == d - 1)
    return L, g, ok, d


def batch(rng, n, B):
    Ls, gs, oks, ds = zip(*[maze(rng, n) for _ in range(B)]); return torch.tensor(np.stack(Ls)).to(DEV), torch.tensor(np.stack(gs)).to(DEV), torch.tensor(np.stack(oks)).to(DEV), np.stack(ds)


def shift(h, k):
    """the neighbour's value seen from each cell, side k (zero outside the sheet); h [B, C, n, n], first sheet index is x"""
    z = torch.zeros_like(h)
    if k == 0: z[:, :, :-1] = h[:, :, 1:]
    if k == 1: z[:, :, 1:] = h[:, :, :-1]
    if k == 2: z[:, :, :, :-1] = h[:, :, :, 1:]
    if k == 3: z[:, :, :, 1:] = h[:, :, :, :-1]
    return z


class Sheet(nn.Module):
    def __init__(s):
        super().__init__(); c = lambda i, o: nn.Conv2d(i, o, 1)
        s.msg = nn.Sequential(c(CH, HID), nn.Tanh(), c(HID, CH)); s.upd = nn.Sequential(c(3 * CH + 1, HID), nn.Tanh(), c(HID, CH)); s.gate = nn.Sequential(c(3 * CH + 1, HID), nn.Tanh(), c(HID, CH))
        s.out = nn.Sequential(c(2 * CH, HID), nn.Tanh(), c(HID, 1))

    def forward(s, L, g, K, noise=0.0):
        B, _, n, _ = L.shape; h = torch.zeros(B, CH, n, n, device=L.device); g = g[:, None]
        for _ in range(K):
            m = s.msg(h); ms = torch.stack([shift(m, k) * L[:, k:k + 1] for k in range(4)], 0)                      # only linked neighbours speak
            x = torch.cat([h, g, ms.max(0).values, ms.sum(0) / L.sum(1, keepdim=True).clamp(min=1)], 1)
            z = torch.sigmoid(s.gate(x)); h = (1 - z) * h + z * torch.tanh(s.upd(x))
            if noise: h = h + noise * torch.randn_like(h)
        lg = torch.cat([s.out(torch.cat([h, shift(h, k)], 1)) for k in range(4)], 1)
        return lg.masked_fill(L == 0, -1e9)


def hand(L, g, K, gam=0.9):
    """the hand rule of mazemem.py: activity = max(goal, 0.9 x best linked neighbour); score of a side = that neighbour's activity"""
    v = g[:, None].clone()
    for _ in range(K): v = torch.maximum(g[:, None], gam * torch.stack([shift(v, k) * L[:, k:k + 1] for k in range(4)], 0).max(0).values)
    return torch.cat([shift(v, k) for k in range(4)], 1).masked_fill(L == 0, -1e9)


def score(lg, L, ok, d, rng, starts=20):
    best = lg.argmax(1).cpu().numpy(); okn = ok.cpu().numpy(); L = L.cpu().numpy(); B, n = best.shape[0], best.shape[1]; todo = d > 0
    right = np.take_along_axis(okn, best[:, None], 1)[:, 0] > 0; cells = float(right[todo].mean()); exact = float(np.mean([right[b][todo[b]].all() for b in range(B)]))
    arr = 0; tot = 0; got = 0; stretch = []
    for b in range(B):
        cs = np.argwhere(todo[b])
        for i in rng.permutation(len(cs))[:starts]:
            a = tuple(cs[i]); tot += 1; d0 = int(d[b][a])
            for st in range(6 * d0 + 21):                                                            # 'arrive': within twice the shortest route (+ 8); 'gets_there': at all (cap: 6 x + 20)
                if d[b][a] == 0: got += 1; arr += st <= 2 * d0 + 8; stretch.append(st / d0); break
                k = best[b][a]
                if not L[b, k][a]: break
                a = (a[0] + DX[k][0], a[1] + DX[k][1])
    return dict(right=cells, exact=exact, arrive=arr / max(tot, 1), gets_there=got / max(tot, 1), stretch=float(np.mean(stretch)) if stretch else None)   # stretch: steps walked / shortest, for those that get there


def test(net, seed=999):
    out = {}
    for n, B in ((8, 200), (16, 100), (32, 30)):
        rng = np.random.default_rng(seed + n); L, g, ok, d = batch(rng, n, B)
        for mult in (3, 6):
            with torch.no_grad(): a = score(net(L, g, mult * n), L, ok, d, np.random.default_rng(1)); h = score(hand(L, g, mult * n), L, ok, d, np.random.default_rng(1))
            out[f'n{n}_K{mult * n}'] = dict(net=a, hand=h, mean_dist=float(d[d > 0].mean()), max_dist=int(d.max()))
    return out


def main():
    seed, steps, B = int(E('SEED', '1')), int(E('STEPS', '3000')), 48; torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Sheet().to(DEV); opt = torch.optim.Adam(net.parameters(), 3e-3)
    npar = sum(p.numel() for p in net.parameters()); name = f'route_{seed}' + E('TAG', ''); t0 = time.time(); hist = []
    for it in range(steps + 1):
        if it % 500 == 0:
            r = test(net) if it % 1000 == 0 or it == steps else None
            if r: hist.append(dict(step=it, **{k: v['net'] for k, v in r.items()})); print(f"step {it:5d}  " + '  '.join(f"{k} right {v['net']['right']:.3f} exact {v['net']['exact']:.2f} arrive {v['net']['arrive']:.2f}" for k, v in r.items() if 'K' in k and k in ('n8_K24', 'n16_K48', 'n32_K96')) + f"  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        n = NS[it % len(NS)]; L, g, ok, d = batch(rng, n, B if n == 8 else B // 2); K = KS[int(rng.integers(len(KS)))] * n // 8                                       # two settle counts, in turn: the answer must rest, not pass by
        lp = F.log_softmax(net(L, g, K, noise=0.05), 1); todo = torch.tensor(d > 0, device=DEV)
        loss = -torch.logsumexp(lp.masked_fill(ok == 0, -1e9), 1)[todo].mean()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if it == int(steps * 0.7):
            for q in opt.param_groups: q['lr'] = 1e-3
    r = test(net); torch.save(dict(state=net.state_dict(), ch=CH, hid=HID), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(seed=seed, steps=steps, ch=CH, hid=HID, nparams=npar, ks=KS, ns=NS), history=hist, test=r, seconds=time.time() - t0), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name} ({npar} numbers): " + '  '.join(f"{k}: right {v['net']['right']:.1%} exact {v['net']['exact']:.0%} arrive {v['net']['arrive']:.0%} (hand {v['hand']['right']:.1%}/{v['hand']['exact']:.0%}/{v['hand']['arrive']:.0%})" for k, v in r.items()), flush=True)


if __name__ == '__main__':
    main()
