"""Brian's Brain with a hidden state. True rule (3 states): off -> on if exactly 2 'on' neighbours; on -> dying; dying -> off.
The model only sees the visible board v = (state == on) and must predict the next visible board.
Every dying cell was 'on' one step earlier, so the hidden state is memory of the previous frame.
Models (tied local volume as in ca.Vol: 8 layers, 3x3 links to own and adjacent layers, 5 settles per frame):
  one : sees v_t only, neurons reset every frame (floor: cannot know which cells are dying)
  two : sees v_t and v_{t-1}, neurons reset every frame (ceiling: the hidden state is given)
  mem : sees v_t only, but its neurons keep their values from frame to frame (must invent the memory itself)
Usage: python bb.py MODEL SEED      -> results/bb/bb_<model>_<seed>.json, runs/bb_<model>_<seed>.pt
Env: STEPS (4000), L (sequence length for training, 8)."""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
torch.set_num_threads(1)
OFF = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0)]


def bb_step(s):
    """s (B,H,W) int8 in {0 off, 1 on, 2 dying}, torus."""
    on = (s == 1).astype(np.int8); n = sum(np.roll(np.roll(on, i, 1), j, 2) for i, j in OFF)
    out = np.zeros_like(s); out[(s == 0) & (n == 2)] = 1; out[s == 1] = 2
    return out


def sequences(rng, B, L, H=16):
    p = rng.uniform(0.05, 0.4, (B, 1, 1)); r = rng.random((B, H, H))
    s = np.where(r < p, 1, np.where(r < p * 1.5, 2, 0)).astype(np.int8)
    burn = rng.integers(0, 20)
    for _ in range(burn): s = bb_step(s)
    seq = [s]
    for _ in range(L): seq.append(bb_step(seq[-1]))
    return np.stack(seq, 1)  # (B, L+1, H, W) full states


class BBVol(nn.Module):
    def __init__(self, kind, D=8, T=5):
        super().__init__(); self.kind, self.D, self.T = kind, D, T
        band = (torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1
        self.register_buffer('band', band[:, :, None, None].float())
        self.K = nn.Parameter(torch.randn(D, D, 3, 3) * 0.3); self.b = nn.Parameter(torch.zeros(D, 1, 1))
        self.win = nn.Parameter(torch.randn(2) * 1.0)
        self.wo = nn.Parameter(torch.randn(D) * 0.3); self.bo = nn.Parameter(torch.zeros(1))

    def frame(self, x, v, vprev):
        """One frame: settle T times driven by the visible board(s). Returns (new neuron state, logits for next v)."""
        if self.kind != 'mem': x = torch.zeros_like(x)
        K = self.K * self.band; drive = self.win[0] * (2 * v - 1)
        if self.kind == 'two': drive = drive + self.win[1] * (2 * vprev - 1)
        for _ in range(self.T):
            pre = Fn.conv2d(Fn.pad(x, (1, 1, 1, 1), mode='circular'), K); pre[:, 0] += drive; x = torch.tanh(pre + self.b)
        return x, torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo

    def run(self, V, feed=None):
        """V (B,L+1,H,W) visible frames. Teacher-forced: logits for frames 1..L from frames 0..L-1.
        feed='closed': after frame 0, feed back its own binarised predictions. Also returns neuron states per frame."""
        B, L1, H, W = V.shape; x = V.new_zeros(B, self.D, H, W); outs, xs = [], []
        v, vprev = V[:, 0], torch.zeros_like(V[:, 0])
        for t in range(L1 - 1):
            x, lg = self.frame(x, v, vprev); outs.append(lg); xs.append(x)
            vprev = v; v = V[:, t + 1] if feed is None else (lg > 0).float()
        return torch.stack(outs, 1), torch.stack(xs, 1)


def train(kind, seed, steps, L, B=32, lr=3e-3):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); m = BBVol(kind)
    opt = torch.optim.Adam(m.parameters(), lr); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps); log = []
    for it in range(steps):
        S = sequences(rng, B, L); V = torch.tensor(S == 1, dtype=torch.float32)
        lg, _ = m.run(V)
        loss = Fn.binary_cross_entropy_with_logits(lg[:, 1:], V[:, 2:])  # skip the first prediction (no past frame yet)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step()
        if (it + 1) % 500 == 0:
            e = evaluate(m, n=64, L=16); log.append((it + 1, e['cell_err'], e['board_ok'])); print(it + 1, e['cell_err'], e['board_ok'], flush=True)
    return m, log


@torch.no_grad()
def evaluate(m, n=256, L=32, seed=999):
    rng = np.random.default_rng(seed); S = sequences(rng, n, L); V = torch.tensor(S == 1, dtype=torch.float32)
    lg, xs = m.run(V); P = (lg[:, 1:] > 0).float(); Y = V[:, 2:]
    out = dict(cell_err=float((P != Y).float().mean()), board_ok=float((P == Y).all(-1).all(-1).float().mean()))
    # where do the errors sit? cells that are dying at t and have exactly 2 on-neighbours (the case one frame cannot resolve)
    St = S[:, 1:-1]; on = (St == 1).astype(np.int8)
    nb = sum(np.roll(np.roll(on, i, 2), j, 3) for i, j in OFF)
    amb = torch.tensor((St == 2) & (nb == 2)); wrong = (P != Y)
    out['share_errors_on_ambiguous'] = float(wrong[amb].sum() / max(wrong.sum(), 1)); out['ambiguous_cell_share'] = float(amb.float().mean())
    # closed loop: feed back its own predictions after frame 1 (frames 0 and 1 given), count steps until first wrong cell
    S2 = sequences(np.random.default_rng(seed + 1), 64, 100); V2 = torch.tensor(S2 == 1, dtype=torch.float32)
    x = V2.new_zeros(64, m.D, 16, 16); v, vp = V2[:, 0], torch.zeros_like(V2[:, 0]); first = np.full(64, 99); alive = np.ones(64, bool)
    for t in range(99):
        x, lg = m.frame(x, v, vp); pred = (lg > 0).float()
        if t >= 1:
            bad = (pred != V2[:, t + 1]).flatten(1).any(1).numpy() & alive; first[bad] = t; alive &= ~bad
        vp = v; v = V2[:, t + 1] if t == 0 else pred
    out['closed_loop_median_steps'] = float(np.median(first)); out['closed_loop_99'] = float((first == 99).mean())
    # does one neuron carry 'dying'? correlation of each (layer) neuron with the dying mask, frames 1..L-1
    X = xs[:, 1:].permute(0, 1, 3, 4, 2).reshape(-1, m.D).numpy(); dmask = (S[:, 1:-1] == 2).reshape(-1).astype(float)
    onmask = (S[:, 1:-1] == 1).reshape(-1).astype(float)
    cors = [float(np.corrcoef(X[:, d], dmask)[0, 1]) if X[:, d].std() > 1e-6 else 0.0 for d in range(m.D)]
    out['neuron_corr_dying'] = [round(c, 3) for c in cors]
    out['neuron_corr_on'] = [round(float(np.corrcoef(X[:, d], onmask)[0, 1]) if X[:, d].std() > 1e-6 else 0.0, 3) for d in range(m.D)]
    # linear probe: can 'dying' be read from the neurons (least squares, threshold 0.5)?
    A = np.c_[X, np.ones(len(X))]; w = np.linalg.lstsq(A, dmask, rcond=None)[0]
    pr = A @ w > 0.5; d = dmask > 0.5
    out['probe_dying_acc'] = float((pr == d).mean()); out['dying_share'] = float(dmask.mean())
    out['probe_dying_recall'] = float(pr[d].mean()); out['probe_dying_precision'] = float(d[pr].mean()) if pr.any() else 0.0
    return out


if __name__ == '__main__':
    kind, seed = sys.argv[1], int(sys.argv[2]); steps = int(os.environ.get('STEPS', 4000)); L = int(os.environ.get('L', 8))
    t0 = time.time(); m, log = train(kind, seed, steps, L); r = evaluate(m)
    r.update(kind=kind, seed=seed, steps=steps, L=L, log=log, secs=round(time.time() - t0))
    os.makedirs('results/bb', exist_ok=True); torch.save(m.state_dict(), f'runs/bb_{kind}_{seed}.pt')
    json.dump(r, open(f'results/bb/bb_{kind}_{seed}.json', 'w'), indent=1); print(json.dumps(r), flush=True)
