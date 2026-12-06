"""Part 2 of the looping test: teach the STEP, then loop it.

loopx.py trains a looped volume end to end (only the final answer is scored); it is free to find any
mechanism that fits the trained sizes. Here the volume is taught one step of an iteration whose
repetition gives the answer for any size, then at test its own output is fed back as its input
(the loop goes through the input/output, a hard 0/1 read-out each time: a resting point between steps).

TASK (one step; repeated until nothing changes)
  add     state (a, b): a' = a xor b, b' = (a and b) moved up one place. Repeating it gives a+b in a once b = 0.
  mvplace dot at p with a bar of k cells behind it: the dot moves one cell forward and the bar loses a cell.
          With no bar the dot stays. Repeating it moves the dot by k.
  mvrate  dot at p carrying v/4: moves one cell toward sign(v), carries (v - sign v)/4. v = 0 stays.
Training sizes as loopx.py (8 bits; |v| <= 4 on a 16-cell row). Tests as loopx.py (to 256 bits, |v| to 24).

MODEL  tied (one rule, K settles per step) | plain (K separate layers per step)
LOOP at test: hard (threshold each step; rate value kept as a number) and soft (raw sigmoids fed back).
Usage: python loopstep.py MODEL TASK SEED   env STEPS (1500), K (3), TAG
"""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loopx import add_bits, VTR, WTR_MOVE, ADD_BITS
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
HERE = os.path.dirname(os.path.abspath(__file__))
D, NOISE = 12, 0.1
K = int(os.environ.get('K', '3'))


class StepVol(nn.Module):
    def __init__(self, model):
        super().__init__(); self.model = model
        band = ((torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1).float()
        self.register_buffer('band', band[:, :, None])
        n = K if model == 'plain' else 1
        self.Kr = nn.Parameter(torch.randn(n, D, D, 3) * 0.3); self.Kg = nn.Parameter(torch.randn(n, D, D, 3) * 0.3)
        self.b = nn.Parameter(torch.zeros(n, D, 1)); self.bg = nn.Parameter(torch.full((n, D, 1), -1.0))
        self.win = nn.Parameter(torch.randn(2, 2)); self.bin = nn.Parameter(torch.zeros(2, 1))
        self.wo = nn.Parameter(torch.randn(2, D) * 0.3); self.bo = nn.Parameter(torch.zeros(2, 1))

    def forward(self, u):  # (B,2,W) -> (B,2,W) outputs (logit for 0/1 channels, value for rate channel)
        inp = torch.einsum('ij,bjw->biw', self.win, u) + self.bin
        x = u.new_zeros(u.shape[0], D, u.shape[2])
        for t in range(K):
            if self.training: x = x + NOISE * torch.randn_like(x)
            l = 0 if self.model == 'tied' else t
            pre = Fn.conv1d(Fn.pad(x, (1, 1)), self.Kr[l] * self.band) + self.b[l]
            pre = torch.cat([pre[:, :2] + inp, pre[:, 2:]], 1)
            gg = torch.sigmoid(Fn.conv1d(Fn.pad(x, (1, 1)), self.Kg[l] * self.band) + self.bg[l])
            x = (1 - gg) * x + gg * torch.tanh(pre)
        return torch.einsum('cd,bdw->bcw', self.wo, x) + self.bo


# ---- one step of each iteration, on numpy states (B,2,W)
def step_add(s):
    a, b = s[:, 0].astype(bool), s[:, 1].astype(bool)
    c = np.zeros_like(b); c[:, 1:] = (a & b)[:, :-1]
    return np.stack([a ^ b, c], 1).astype(np.float32)


def move_state(p, v, W, code):
    n = len(p); s = np.zeros((n, 2, W), np.float32); s[np.arange(n), 0, p] = 1
    for i in range(n):
        if code == 'place':
            for k in range(1, abs(v[i]) + 1): s[i, 1, p[i] - np.sign(v[i]) * k] = 1
        else: s[i, 1, p[i]] = v[i] / VTR
    return s


def step_move(p, v):
    sg = np.sign(v); return p + sg, v - sg


def train_batch(rng, task, n=128):
    if task == 'add':
        W = ADD_BITS + 1; L = np.where(rng.random(n) < 0.5, W, rng.integers(1, W + 1, n))  # half fill the top cell: later states do
        m = np.arange(W)[None] < L[:, None]
        a = (rng.random((n, W)) < 0.5) & m; b = (rng.random((n, W)) < 0.5) & m
        s = np.stack([a, b], 1).astype(np.float32); return s, step_add(s)
    W = WTR_MOVE; v = rng.integers(0, VTR + 1, n) * rng.choice([-1, 1], n); av = np.abs(v)
    p = (av + rng.random(n) * (W - 2 * av)).astype(int)
    p2, v2 = step_move(p, v)
    return move_state(p, v, W, task[2:]), move_state(p2, v2, W, task[2:])


def loss_fn(task, out, tgt):
    # the single dot cell is weighted up (PW, default 3): unweighted, the stop case (no bar: stay) was never learned
    pw = torch.tensor(float(os.environ.get("PW", "3")))
    if task == 'mvrate':  # dot channel 0/1; value channel regressed
        return Fn.binary_cross_entropy_with_logits(out[:, 0], tgt[:, 0], pos_weight=pw) + 4 * Fn.mse_loss(out[:, 1], tgt[:, 1])
    if task == 'mvplace':
        return Fn.binary_cross_entropy_with_logits(out[:, 0], tgt[:, 0], pos_weight=pw) + Fn.binary_cross_entropy_with_logits(out[:, 1], tgt[:, 1])
    return Fn.binary_cross_entropy_with_logits(out, tgt)


def to_state(task, out, hard):
    if task == 'mvrate':
        d = (out[:, :1] > 0).float() if hard else torch.sigmoid(out[:, :1])
        val = out[:, 1:]
        if hard: val = torch.round(val * VTR) / VTR * (d > 0.5).float()  # a rate value snapped to the nearest step
        return torch.cat([d, val], 1)
    return (out > 0).float() if hard else torch.sigmoid(out)


@torch.no_grad()
def run_loop(m, task, s, iters, hard):
    x = torch.tensor(s)
    for _ in range(iters): x = to_state(task, m(x), hard)
    return x


@torch.no_grad()
def evaluate(m, task):
    m.eval(); res = {}
    if task == 'add':
        for n in [8, 16, 32, 64, 128, 256]:
            rng = np.random.default_rng(n); W = n + 1; msk = np.arange(W)[None] < n
            a = (rng.random((256, W)) < 0.5) & msk; b = (rng.random((256, W)) < 0.5) & msk
            pa = (rng.random((64, W)) < 0.5) & msk; pb = (~pa) & msk
            ca, cb = pa.copy(), pb.copy(); ca[:, 0] = 1; cb[:, 0] = 1; na, nb = pa.copy(), pb.copy(); na[:, 0] = 0; nb[:, 0] = 0
            r = {}
            for name, A, B in [('random', a, b), ('chain', np.concatenate([ca, na]), np.concatenate([cb, nb]))]:
                S = add_bits(A, B); s0 = np.stack([A, B], 1).astype(np.float32)
                one = step_add(s0); P1 = (m(torch.tensor(s0)) > 0).numpy()
                r[name + '_step'] = round(float((P1 == one).all((1, 2)).mean()), 4)
                for hard in [True, False]:
                    x = run_loop(m, task, s0, W + 1, hard).numpy()
                    r[name + ('_hard' if hard else '_soft')] = round(float(((x[:, 0] > 0.5) == S).all(1).mean()), 4)
            res[f'n{n}'] = r
    else:
        code = task[2:]
        for v in [1, 2, 4, 6, 8, 12, 16, 24]:
            rng = np.random.default_rng(100 + v); W = 3 * v + 8
            vv = v * rng.choice([-1, 1], 256); p = (v + rng.random(256) * (W - 2 * v)).astype(int)
            s0 = move_state(p, vv, W, code); r = {}
            p1, v1 = step_move(p, vv); one = move_state(p1, v1, W, code)
            o = to_state(task, m(torch.tensor(s0)), True).numpy()
            r['step'] = round(float((np.abs(o - one) < 0.06).all((1, 2)).mean()), 4)
            for hard in [True, False]:
                x = run_loop(m, task, s0, W, hard).numpy()   # more steps than needed: must stay put at the end
                r['hard' if hard else 'soft'] = round(float((x[:, 0].argmax(1) == p + vv).mean()), 4)
            res[f'v{v}'] = r
    return res


if __name__ == '__main__':
    model, task, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    steps = int(os.environ.get('STEPS', '1500')); tag = os.environ.get('TAG', '')
    rng = np.random.default_rng(seed); torch.manual_seed(seed); t0 = time.time()
    m = StepVol(model); opt = torch.optim.Adam(m.parameters(), 3e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    log = []
    for it in range(steps):
        s, t = train_batch(rng, task); loss = loss_fn(task, m(torch.tensor(s)), torch.tensor(t))
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step()
        if it % 100 == 0 or it == steps - 1: log.append((it, round(loss.item(), 5))); print(it, round(loss.item(), 5), flush=True)
    out = dict(model=model, task=task, seed=seed, steps=steps, K=K, params=sum(p.numel() for p in m.parameters()), log=log)
    out['test'] = evaluate(m, task); out['secs'] = round(time.time() - t0)
    os.makedirs(f'{HERE}/results', exist_ok=True); os.makedirs(f'{HERE}/runs', exist_ok=True)
    name = f'loopstep_{task}_{model}_{seed}{tag}'
    torch.save(m.state_dict(), f'{HERE}/runs/{name}.pt'); json.dump(out, open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(json.dumps(out['test']), flush=True)
