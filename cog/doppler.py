"""School 4: Doppler and moiré ears. Usage: python doppler.py A|B SEED"""
import sys, json, math, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1)
MATE, DECOY, DECOY_NOTE = [0.0, math.log(2), math.log(3)], [0.0, math.log(2.4), math.log(3.3)], math.log(1.07)
LO, HI = -0.45, math.log(3.3) + DECOY_NOTE + 0.45          # the log-pitch range the ear covers (own note = 0)

def songs(rng, n, dmax):
    mate = rng.random(n) < 0.5; d = rng.uniform(-dmax, dmax, n); amp = rng.uniform(0.3, 1.0, n)
    parts = np.where(mate[:, None], np.array(MATE)[None], np.array(DECOY)[None] + DECOY_NOTE) + d[:, None]
    return parts, amp, mate, d

def ear(parts, amp, centres, widths, noise, rng):   # channel response = sum over partials of a Gaussian tuning on log pitch
    r = (amp[:, None, None] * np.exp(-0.5 * ((parts[:, :, None] - centres[None, None]) / widths[None, None]) ** 2)).sum(1)
    return (r + noise * rng.standard_normal(r.shape)).astype(np.float32)

def design(name):
    if name == 'uniform_broad': c = np.linspace(LO, HI, 12); w = np.full(12, (HI - LO) / 11 * 0.8)
    elif name == 'uniform_sharp': c = np.linspace(LO, HI, 12); w = np.full(12, (HI - LO) / 11 * 0.25)
    elif name == 'moire':   # two grids of 6, spacings in ratio 1.1, both starting at LO: their lines drift in and out of step (a vernier)
        s1 = (HI - LO) / 5.5; c = np.concatenate([LO + s1 * np.arange(6), LO + s1 / 2 + s1 * 1.1 * np.arange(6)]); c = np.clip(c, LO, HI + 0.3)
        w = np.full(12, (HI - LO) / 11 * 0.8)
    elif name == 'dense48': c = np.linspace(LO, HI, 48); w = np.full(48, (HI - LO) / 47 * 0.8)
    return c, w

class MLP(nn.Module):
    def __init__(s, n): super().__init__(); s.f = nn.Sequential(nn.Linear(n, 48), nn.Tanh(), nn.Linear(48, 48), nn.Tanh(), nn.Linear(48, 2))
    def forward(s, x): o = s.f(x); return o[:, 0], o[:, 1]          # mate logit, d estimate

class Shared(nn.Module):    # the same small rule at every channel position (a 1-D convolution), then soft max (recognition) and peak place (d)
    def __init__(s, spacing):
        super().__init__(); s.sp = spacing; s.c = nn.Sequential(nn.Conv1d(1, 8, 9, padding=4), nn.Tanh(), nn.Conv1d(8, 8, 9, padding=16, dilation=4), nn.Tanh(), nn.Conv1d(8, 2, 1))
        s.ref = nn.Parameter(torch.tensor(0.0)); s.sc = nn.Parameter(torch.tensor(1.0)); s.b = nn.Parameter(torch.tensor(0.0))
    def forward(s, x):
        m = s.c(x[:, None])                                          # B, 2, C
        logit = s.sc * torch.logsumexp(m[:, 0], 1) + s.b
        w = torch.softmax(m[:, 1] * 5, 1); pos = (w * torch.arange(x.shape[1], dtype=torch.float32)).sum(1)
        return logit, pos * s.sp - s.ref                             # d = where the song's peak sits, in log-pitch

def run(exp, seed):
    rng = np.random.default_rng(seed); torch.manual_seed(seed); out = {}
    if exp == 'A': arms = [(n, nz) for n in ('uniform_broad', 'uniform_sharp', 'moire') for nz in (0.02, 0.1)]
    else: arms = [(n, 0.05) for n in ('mlp', 'shared')]
    for arm, nz in arms:
        c, w = design('dense48' if exp == 'B' else arm); dtr = 0.25 if exp == 'A' else 0.08
        net = MLP(len(c)) if (exp == 'A' or arm == 'mlp') else Shared(float(c[1] - c[0]))
        opt = torch.optim.Adam(net.parameters(), 3e-3)
        for it in range(3000):
            parts, amp, mate, d = songs(rng, 256, dtr); x = torch.tensor(ear(parts, amp, c, w, nz, rng))
            lg, de = net(x); y = torch.tensor(mate, dtype=torch.float32); dt = torch.tensor(d, dtype=torch.float32)
            loss = nn.functional.binary_cross_entropy_with_logits(lg, y) + 50 * ((de - dt) ** 2 * y).sum() / y.sum()
            opt.zero_grad(); loss.backward(); opt.step()
            if it == 2200: opt.param_groups[0]['lr'] = 1e-3
        res = {}
        with torch.no_grad():
            trng = np.random.default_rng(99)
            for tname, dmax in (('d +-0.08', 0.08), ('d +-0.25', 0.25)) if exp == 'B' else (('d +-0.25', 0.25),):
                parts, amp, mate, d = songs(trng, 4000, dmax)
                if exp == 'B' and tname == 'd +-0.25':   # only shifts beyond the trained range
                    keep = np.abs(d) > 0.10; parts, amp, mate, d = parts[keep], amp[keep], mate[keep], d[keep]
                lg, de = net(torch.tensor(ear(parts, amp, c, w, nz, trng)))
                acc = float(((lg > 0).numpy() == mate).mean()); err = float(np.abs(de.numpy() - d)[mate].mean())
                res[tname] = dict(recognition=round(acc, 3), d_error=round(err, 4))
        key = f'{arm} noise {nz}'; out[key] = res; print(seed, key, res, flush=True)
    json.dump(out, open(f'res_doppler_{exp}{"v2" if exp == "B" else ""}_{seed}.json', 'w'))

if __name__ == '__main__': run(sys.argv[1], int(sys.argv[2]))
