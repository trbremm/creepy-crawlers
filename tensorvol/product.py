"""Products on a ring field versus a tensor (thread "Compare volumes with tensors", log 2026-12-13 12:20).

Is L14 ("tanh cells cannot make a product") a law of the volume's form or of the cells that were schooled? A ring of n = 16 m points at
angles th_i. Inputs reach the ring through an arrow port, so each input is a first harmonic: z_i = sum_k x_k (p_k cos th_i + q_k sin th_i)
+ base(th_i); h_i = tanh(z_i); output = mean_i c(th_i) h_i (density-averaged). Settled, no recurrence. numpy only, hand gradients, Adam.

Arms (ARMS=A,B,C,T,Td):
  A  base constant,        read-out harmonic 1 only (the port arrow)
  B  base harmonics 0-3,   read-out harmonic 1 only
  C  base constant,        read-out harmonics 0-2
  C2, C4  as C with 2 or 4 ring slices on the same port (each its own constant base, input gains, read-out)
  T  tensor: 16 free tanh units (own input weights, bias, read-out), mean read-out, fixed size in training
  Td tensor schooled with random unit dropping (keep 50-100% per batch): the tensor's "mixed-density school"
Volumes are schooled at a density drawn per batch from 1/2x to 3x (even ring, random phase, jitter 0.08 rad).
Test: densities 0.5,1,2,3,8; 20 draws each; placement even+jitter and uniform random. For a tensor, m<1 keeps a random share of its units,
m>1 makes m jittered copies of each unit (parameter noise 0.05), the same as library/density.py does to points.
Score: RMSE / std(target) on 4096 fresh inputs (1.0 = no better than answering 0).
  python tensorvol/product.py            -> tensorvol/results/product.json
  TARGETS=ab,abc,aa SEEDS=1,2,3 STEPS=3000"""
import os, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
N0, JIT, PJIT = 16, 0.08, 0.05
TARGET_FN = dict(ab=(2, lambda x: x[:, 0] * x[:, 1]), abc=(3, lambda x: x[:, 0] * x[:, 1] * x[:, 2]), aa=(1, lambda x: x[:, 0] ** 2),
                 a=(1, lambda x: x[:, 0]))
ARMS = dict(A=(0, (1,)), B=(3, (1,)), C=(0, (0, 1, 2)), C2=(0, (0, 1, 2), 2), C4=(0, (0, 1, 2), 4))
# volume arms: (base harmonics, read-out harmonics[, slices]); C2/C4 stack 2 or 4 ring slices that hear the same port, each with its own
# constant base, input gains and read-out (two radial curves instead of one), output = sum of the slices' means


def harm(th, ks):
    cols = []
    for k in ks:
        cols += [np.ones_like(th)] if k == 0 else [np.cos(k * th), np.sin(k * th)]
    return np.stack(cols, -1)


def place(m, rng, how='even'):
    n = max(2, int(round(N0 * m)))
    if how == 'even': th = rng.uniform(0, 2 * np.pi) + 2 * np.pi * np.arange(n) / n + JIT * rng.standard_normal(n)
    else: th = rng.uniform(0, 2 * np.pi, n)
    return th


class Ring:
    def __init__(self, K, hb, hr, rng, S=1):
        self.K, self.hb, self.hr, self.S = K, hb, hr, S
        self.P = dict(w=0.5 * rng.standard_normal((S, K, 2)), b=0.3 * rng.standard_normal((S, harm(np.zeros(1), range(hb + 1)).shape[-1])),
                      r=0.5 * rng.standard_normal((S, harm(np.zeros(1), hr).shape[-1])))

    def nparams(self): return sum(v.size for v in self.P.values())

    def forward(self, x, th):
        H1 = harm(th, (1,))                                  # (n, 2)
        Hb = harm(th, range(self.hb + 1)); Hr = harm(th, self.hr)
        z = np.einsum('bk,skc,nc->sbn', x, self.P['w'], H1) + np.einsum('nc,sc->sn', Hb, self.P['b'])[:, None]   # (S, B, n)
        h = np.tanh(z); c = np.einsum('nc,sc->sn', Hr, self.P['r']); y = np.einsum('sbn,sn->b', h, c) / len(th)
        return y, (x, H1, Hb, Hr, h, c)

    def grad(self, dy, cache):
        x, H1, Hb, Hr, h, c = cache; n = c.shape[-1]
        g = dict(r=np.einsum('sbn,b,nc->sc', h, dy, Hr) / n)
        dz = dy[None, :, None] * c[:, None] / n * (1 - h ** 2)
        g['w'] = np.einsum('bk,sbn,nc->skc', x, dz, H1); g['b'] = np.einsum('sbn,nc->sc', dz, Hb)
        return g

    def draw(self, m, rng, how='even'): return place(m, rng, how)


class Tensor:
    def __init__(self, K, n, rng):
        self.K, self.n = K, n
        self.P = dict(w=0.5 * rng.standard_normal((n, K)), b=0.3 * rng.standard_normal(n), r=0.5 * rng.standard_normal(n))

    def nparams(self): return sum(v.size for v in self.P.values())

    def forward(self, x, units):
        w, b, r = units
        h = np.tanh(x @ w.T + b[None]); y = h @ r / len(r)
        return y, (x, h, r)

    def grad(self, dy, cache, idx):
        x, h, r = cache; n = len(r)
        dr = h.T @ dy / n; dz = dy[:, None] * r[None] / n * (1 - h ** 2)
        g = {k: np.zeros_like(v) for k, v in self.P.items()}
        np.add.at(g['r'], idx, dr); np.add.at(g['w'], idx, dz.T @ x); np.add.at(g['b'], idx, dz.sum(0))
        return g

    def draw(self, m, rng, how='even'):
        """keep a random share (m < 1) or make jittered copies (m > 1) of the units"""
        if m < 1: idx = np.sort(rng.choice(self.n, max(1, int(round(m * self.n))), replace=False)); noise = 0.0
        elif m == 1: idx = np.arange(self.n); noise = 0.0
        else: idx = np.repeat(np.arange(self.n), int(round(m))); noise = PJIT
        w, b, r = self.P['w'][idx], self.P['b'][idx], self.P['r'][idx]
        if noise: w = w + noise * rng.standard_normal(w.shape); b = b + noise * rng.standard_normal(b.shape); r = r + noise * rng.standard_normal(r.shape)
        return (w, b, r), idx


def adam_step(P, g, st, lr, t, b1=0.9, b2=0.999):
    for k in P:
        st.setdefault(k, [np.zeros_like(P[k]), np.zeros_like(P[k])])
        mo, v = st[k]; mo[:] = b1 * mo + (1 - b1) * g[k]; v[:] = b2 * v + (1 - b2) * g[k] ** 2
        P[k] -= lr * (mo / (1 - b1 ** t)) / (np.sqrt(v / (1 - b2 ** t)) + 1e-8)


def school(arm, target, seed, steps):
    K, fn = TARGET_FN[target]; rng = np.random.default_rng(seed)
    net = Tensor(K, N0, rng) if arm.startswith('T') else Ring(K, *ARMS[arm][:2], rng, *ARMS[arm][2:])
    st = {}; lr = 0.02
    for t in range(1, steps + 1):
        x = rng.uniform(-1, 1, (256, K)); y = fn(x)
        if arm == 'T': units, idx = net.draw(1, rng)
        elif arm == 'Td': units, idx = net.draw(rng.uniform(0.5, 1.0), rng)
        else: units = net.draw(float(np.exp(rng.uniform(np.log(0.5), np.log(3.0)))), rng)
        out, cache = net.forward(x, units)
        dy = 2 * (out - y) / len(y)
        g = net.grad(dy, cache, idx) if arm.startswith('T') else net.grad(dy, cache)
        adam_step(net.P, g, st, lr * (0.1 if t > 0.8 * steps else 1.0), t)
    return net


def test(net, arm, target, draws=20):
    K, fn = TARGET_FN[target]; rng = np.random.default_rng(999)
    x = rng.uniform(-1, 1, (4096, K)); y = fn(x); sd = y.std(); res = {}
    for how in ('even', 'random'):
        for m in (0.5, 1, 2, 3, 8):
            r = []
            for d in range(draws):
                drng = np.random.default_rng(10000 + 100 * d + int(10 * m))
                units = net.draw(m, drng, how)
                if arm.startswith('T'): units = units[0]
                out, _ = net.forward(x, units); r.append(float(np.sqrt(((out - y) ** 2).mean()) / sd))
                if arm.startswith('T') and m == 1: break      # a tensor at its own size has one draw
            res[f'{how}_{m:g}'] = dict(median=float(np.median(r)), worst=float(np.max(r)))
        if arm.startswith('T'): break                        # placement means nothing to a tensor
    return res


def main():
    arms = os.environ.get('ARMS', 'A,B,C,T,Td').split(','); targets = os.environ.get('TARGETS', 'ab,abc,aa').split(',')
    seeds = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]; steps = int(os.environ.get('STEPS', '3000'))
    rows = []; t0 = time.time()
    for target in targets:
        for arm in arms:
            for seed in seeds:
                net = school(arm, target, seed, steps); sc = test(net, arm, target)
                row = dict(arm=arm, target=target, seed=seed, params=net.nparams(), **{k: round(v['median'], 4) for k, v in sc.items()},
                           worst={k: round(v['worst'], 4) for k, v in sc.items()})
                row['P'] = {k: np.round(v, 6).tolist() for k, v in net.P.items()}
                rows.append(row); print(json.dumps({k: v for k, v in row.items() if k not in ('worst', 'P')}), f'{time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); out = f'{HERE}/results/product{os.environ.get("TAG", "")}.json'
    json.dump(dict(steps=steps, n0=N0, jitter=JIT, rows=rows), open(out, 'w'), indent=1); print('wrote', out)


if __name__ == '__main__':
    main()
