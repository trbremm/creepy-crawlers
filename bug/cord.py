"""Cord: a relay chain (one slice per body segment) that carries the steer line from the head to the tail (bug/, LOG 2026-12-08 06:05).
Same part as ribbon/gait.py (open chain of slices, board.py volume), same runner (gait.run_t: the head slice's input channel 0 is the line,
every slice gets channel 1 = +1). Job `relay`: y_i(t) = y_{i-1}(t - 1), y_{-1} = the line. Unlike the gait wave the line is SLOW: random steps
and ramps that hold for 8-60 ticks, values in [-1, 1], so the part must pass steady values on (no fading to 0) and still follow changes.
  SEED=1 python cord.py          -> ../ribbon/runs/cord_relay_s<seed>.pt, results/cord_relay_s<seed>.json
Score as gait.py: a slice follows when its RMSE against the design (after arrival + 6 ticks) is < 0.25; tested alone at 6, 12, 24, 96 slices."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); RIB = os.path.join(HERE, '..', 'ribbon'); sys.path.insert(0, RIB)
os.environ.setdefault('LAG', '1')
import gait as G
Bd, W2 = G.Bd, G.W2
SEED, STEPS, NSEG, BATCH, WARM, TOL = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '4000')), int(os.environ.get('NSEG', '12')), 32, 6, 0.25
os.makedirs(f'{HERE}/results', exist_ok=True)


def line(B, T, rng):
    """random steps and ramps: hold a value for 8-60 ticks, then move to a new one over 0-12 ticks"""
    out = np.zeros((B, T), np.float32)
    for b in range(B):
        t, v = 0, rng.uniform(-1, 1)
        while t < T:
            hold = int(rng.integers(8, 61)); out[b, t:t + hold] = v; t += hold
            nv = rng.choice([rng.uniform(-1, 1), 0.0, rng.choice([-1.0, 1.0])]); ramp = int(rng.integers(0, 13))
            if ramp: out[b, t:t + ramp] = np.linspace(v, nv, ramp + 2)[1:-1][:max(0, min(ramp, T - t))]; t += ramp
            v = nv
    return torch.tensor(out)


def design(x, S, T):
    Y = torch.zeros(x.shape[0], T, S)
    for i in range(S): Y[:, i + 1:, i] = x[:, :T - i - 1]
    return Y, [i + 1 + WARM for i in range(S)]


@torch.no_grad()
def score(p, S, rng, B=64):
    T = S + WARM + 120; x = line(B, T, rng); Y, start = design(x, S, T); out = G.run_t([p, p], [1] * S, x, T); m = G.mask(start, T)
    rmse = torch.sqrt((((out - Y) ** 2) * m[None]).sum((0, 1)) / (m.sum(0) * B)); ok = (rmse < TOL).float()
    return dict(followed=float(ok.mean()), tail=bool(ok[-1] > 0), rmse_tail=float(rmse[-1]), rmse_median=float(rmse.median()))


def main():
    name = f'cord_relay_s{SEED}'; torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 100); net = W2.Vol(SEED)
    opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        T = NSEG + WARM + 60; x = line(BATCH, T, rng); Y, start = design(x, NSEG, T); m = G.mask(start, T)
        out = G.run_t([Bd.params(net), Bd.params(net)], [1] * NSEG, x, T, W2.NOISE)
        loss = (((out - Y) ** 2) * m[None]).sum() / (m.sum() * BATCH)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'{name} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    torch.save(dict(state=net.state_dict()), f'{RIB}/runs/{name}.pt'); p = Bd.params(net, True)
    ev = {n: score(p, n, np.random.default_rng(900 + n)) for n in (6, 12, 24, 96)}
    for k, v in ev.items(): print(name, k, v, flush=True)
    json.dump(dict(name=name, seed=SEED, steps=STEPS, nseg=NSEG, hist=hist, test=ev, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
