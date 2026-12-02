"""GPU / batched version of worm_es.py: snake and snail physics (worm.py) and the cell / cellt controllers in torch, so a
whole ES population is simulated as one batch (DEVICE: cuda if available, else cpu). Same env vars, fitness and ES as
worm_es.py (MODE, KIND in cell|cellt, INIT (serp, or the name of a run in runs/ to start from), SEED, NSEG, GENS, POP, SIGMA, LR, STEPS, TAG), plus EPIS (episodes per candidate)
TESTWORKERS, STEER, STEERFIT, TURNT, TURNK (as in milli_torch.py: episodes at command -1, 0, +1; distance + TURNW * command * heading for +-1). The final test reuses worm_es.score (numpy), so test numbers are comparable with the CPU runs.
-> runs/worm_<mode>_<kind>_<seed><tag>_gpu.npz (or _torch on the CPU). Equivalence check: python worm_torch.py check"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import worm, worm_es
from crawl import DT
E = os.environ.get


def rollout_batch(theta, mode, ns, steps, b0, phi0, target=False, cmd=0.0, heading=False):
    """theta (B, 38); b0 (B, ns-1) start bends; phi0 (B, ns) start phases. Returns centroid displacement x, y (B,)."""
    dev, dt = theta.device, theta.dtype; B = theta.shape[0]; k = torch.arange(ns, device=dev)
    w0 = 2 * np.pi * torch.exp(theta[:, 0]); Fp = theta[:, 1:7]; cw = theta[:, 7:9]; cpsi = theta[:, 9:11]; W = theta[:, 11:38].reshape(B, 3, 9)
    nb = torch.stack([k - 1, k + 1], 1); ok = (nb >= 0) & (nb < ns); nb = torch.where(ok, nb, torch.zeros_like(nb)); ok = ok.to(dt)
    b = b0.clone(); e = torch.zeros(B, ns, device=dev, dtype=dt); g = torch.full((B, ns), 0.5 if mode == 'snail' else 1.0, device=dev, dtype=dt)
    phi = phi0.clone(); vs = torch.zeros(B, ns, 2, device=dev, dtype=dt); pos = torch.zeros(B, 2, device=dev, dtype=dt); th = torch.zeros(B, device=dev, dtype=dt)
    z1 = torch.zeros(B, 1, device=dev, dtype=dt); one = torch.ones(B, ns, 1, device=dev, dtype=dt); cmdv = (cmd.to(dt)[:, None, None].expand(B, ns, 1) if torch.is_tensor(cmd) else torch.full((B, ns, 1), float(cmd), device=dev, dtype=dt))

    def shape(b, e):
        psi = torch.cat([z1, torch.cumsum(b, 1)], 1); d = torch.stack([torch.cos(psi), torch.sin(psi)], 2); L = worm.SEG * (1 + e)
        c = torch.cat([torch.zeros(B, 1, 2, device=dev, dtype=dt), -torch.cumsum(L[:, :-1, None] / 2 * d[:, :-1] + L[:, 1:, None] / 2 * d[:, 1:], 1)], 1)
        return c, psi

    def centroid(b, e, pos, th):
        m = shape(b, e)[0].mean(1); cs, sn = torch.cos(th), torch.sin(th)
        return pos + torch.stack([cs * m[:, 0] - sn * m[:, 1], sn * m[:, 0] + cs * m[:, 1]], 1)

    c0 = centroid(b, e, pos, th); eye = 1e-6 * torch.eye(3, device=dev, dtype=dt)
    for t in range(steps):
        seg = torch.stack([torch.cat([b, z1], 1) / worm.BMAX, e / worm.EMAX, g, vs[..., 0], vs[..., 1]], 2)
        coup = (ok * cw[:, None, :] * torch.sin(phi[:, nb] - phi[..., None] - cpsi[:, None, :])).sum(2)
        phi = phi + (w0[:, None] * (1 + torch.tanh(torch.einsum('bnk,bk->bn', torch.cat([seg, cmdv], 2), Fp))) + 2 * np.pi * coup) * DT
        x = torch.cat([torch.cos(phi)[..., None], torch.sin(phi)[..., None], seg, cmdv, one], 2)
        act = torch.tanh(torch.einsum('bnk,bok->bno', x, W))
        if target: act = torch.clamp(4.0 * (act - torch.stack([seg[..., 0], seg[..., 1], seg[..., 2] * 2 - 1], 2)), -1, 1)
        b2 = torch.clamp(b + worm.VB * act[:, :-1, 0] * DT, -worm.BMAX, worm.BMAX)
        e2 = torch.clamp(e + worm.VE * act[..., 1] * DT, -worm.EMAX, worm.EMAX) if mode == 'snail' else e
        uc = (shape(b2, e2)[0] - shape(b, e)[0]) / DT; c, psi = shape((b + b2) / 2, (e + e2) / 2)
        Jp = torch.stack([-c[..., 1], c[..., 0]], 2); G = torch.zeros(B, ns, 2, 3, device=dev, dtype=dt); G[..., 0, 0] = 1; G[..., 1, 1] = 1; G[..., :, 2] = Jp
        tv = torch.stack([torch.cos(psi), torch.sin(psi)], 2); nv = torch.stack([-tv[..., 1], tv[..., 0]], 2); sgn = torch.ones(B, ns, device=dev, dtype=dt)
        for it in range(2 if mode == 'snake' else 1):
            if mode == 'snake': mt = torch.where(sgn < 0, worm.MU_B, worm.MU_F); mn = torch.full_like(mt, worm.MU_N)
            else: mt = mn = worm.MU_LO + (worm.MU_HI - worm.MU_LO) * g
            M = mt[..., None, None] * tv[..., :, None] * tv[..., None, :] + mn[..., None, None] * nv[..., :, None] * nv[..., None, :]
            A = torch.einsum('bkia,bkij,bkjc->bac', G, M, G) + eye; bb = -torch.einsum('bkia,bkij,bkj->ba', G, M, uc)
            v = torch.linalg.solve(A, bb); vel = v[:, None, :2] + v[:, None, 2:3] * Jp + uc; sgn = (vel * tv).sum(2)
        vs = torch.stack([(vel * tv).sum(2), (vel * nv).sum(2)], 2)
        w = v[:, 2] * DT; small = w.abs() < 1e-9; ws = torch.where(small, torch.ones_like(w), w)
        s_ = torch.where(small, torch.ones_like(w), torch.sin(ws) / ws); c1 = torch.where(small, torch.zeros_like(w), (1 - torch.cos(ws)) / ws)
        dx, dy = DT * (s_ * v[:, 0] - c1 * v[:, 1]), DT * (c1 * v[:, 0] + s_ * v[:, 1]); ct, st = torch.cos(th), torch.sin(th)
        pos = pos + torch.stack([ct * dx - st * dy, st * dx + ct * dy], 1); th = th + w; b, e = b2, e2
        if mode == 'snail': g = torch.clamp(g + worm.VG * act[..., 2] * DT, 0, 1)
    d = centroid(b, e, pos, th) - c0
    return (d[:, 0], d[:, 1], th) if heading else (d[:, 0], d[:, 1])


def check():
    for mode, kind in (('snake', 'cellt'), ('snail', 'cell'), ('snail', 'cellt')):
        th = worm_es.Cell().init(np.random.default_rng(3)); seed, ns = 200_004, 12
        env = worm.Worm(ns, mode); env.reset(seed); b0 = env.b.copy(); phi0 = np.random.default_rng(seed + 1).uniform(0, 2 * np.pi, ns)
        r = worm_es.rollout(kind, th, seed, mode, ns, 300); T = lambda z: torch.tensor(np.asarray(z)[None], dtype=torch.float64)
        x, y = rollout_batch(T(th), mode, ns, 300, T(b0), T(phi0), target=kind == 'cellt')
        print(f'{mode} {kind}: numpy x {r["x"]:.6f} y {r["y"]:.6f} | torch x {x.item():.6f} y {y.item():.6f}')


def main():
    import multiprocessing as mp
    dev = torch.device(E('DEVICE', 'cuda' if torch.cuda.is_available() else 'cpu')); dt = torch.float32
    mode, kind, seed, gens, pop = E('MODE', 'snake'), E('KIND', 'cellt'), int(E('SEED', '1')), int(E('GENS', '100')), int(E('POP', '64'))
    assert kind in ('cell', 'cellt')
    sigma, lr, ns, steps, epis = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), int(E('NSEG', '12')), int(E('STEPS', '300')), int(E('EPIS', '1'))
    steer, turnw = int(E('STEER', '0')), float(E('TURNW', '4'))
    sfit, turnt, turnk = E('STEERFIT', 'mult'), float(E('TURNT', str(np.pi / 2))), float(E('TURNK', '10'))
    if steer: epis = 3
    tag = ('_steer' if steer else '') + E('TAG', '') + ('_gpu' if dev.type == 'cuda' else '_torch')
    rng = np.random.default_rng(seed); init = E('INIT', '')
    theta = worm_es.Cell().init_serp(rng) if init == 'serp' else np.load(f'{HERE}/runs/{init}.npz')['theta'].copy() if init else worm_es.Cell().init(rng); n = len(theta)
    name = f'worm_{mode}_{kind}_{seed}{tag}'; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    cfg = dict(mode=mode, kind=kind, init=init, seed=seed, gens=gens, pop=pop, sigma=sigma, lr=lr, nseg=ns, steps=steps, nparams=n, epis=epis, steer=steer, turnw=turnw, steerfit=sfit, turn_target=turnt, turnk=turnk, device=str(dev),
               gpu=torch.cuda.get_device_name(0) if dev.type == 'cuda' else None); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time(); pool = mp.Pool(int(E('TESTWORKERS', '4')))
    for gen in range(gens):
        if gen % 20 == 0:
            s = worm_es.score(pool, kind, theta, mode, ns, steps, seeds=range(100_000, 100_005)); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  forward {s['x']:6.2f} m  sideways {s['absy']:5.2f}  {time.time() - t0:4.0f}s", flush=True)
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gr = np.random.default_rng(seed * 1_000_000 + gen)
        b0 = gr.uniform(-0.05, 0.05, (epis, ns - 1)); phi0 = gr.uniform(0, 2 * np.pi, (epis, ns)); T = lambda z: torch.tensor(z, dtype=dt, device=dev)
        cm = T(np.tile([-1.0, 0.0, 1.0] if steer else [0.0] * epis, pop))
        x, y, hd = rollout_batch(T(np.repeat(cand, epis, 0)), mode, ns, steps, T(np.tile(b0, (pop, 1))), T(np.tile(phi0, (pop, 1))), target=kind == 'cellt', cmd=cm, heading=True)
        F = torch.where(cm == 0, x - 0.5 * y.abs(), torch.sqrt(x ** 2 + y ** 2) + turnw * cm * hd if sfit == 'gain' else torch.sqrt(x ** 2 + y ** 2) - turnk * (hd - cm * turnt).abs() if sfit == 'target' else torch.sqrt(x ** 2 + y ** 2) * torch.clamp(1 - (hd - cm * turnt).abs() / turnt, min=0)).reshape(pop, epis).mean(1).cpu().numpy(); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    train_s = time.time() - t0; test = {}
    for L in (6, 12, 20, 32): test[f'{L}_seg'] = worm_es.score(pool, kind, theta, mode, L, steps, stats=True)
    for c in ((-1.0, -0.5, 0.5, 1.0) if steer else (-1.0, 1.0)): test[f'cmd_{c:+.1f}' if steer else f'cmd_{c:+.0f}'] = worm_es.score(pool, kind, theta, mode, ns, steps, cmd=c, seeds=range(200_000, 200_010))
    pool.close()
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind, mode=mode, nseg=ns)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0), train_seconds=round(train_s)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    t = test[f'{ns}_seg']
    print(f"--- {name}: " + '; '.join(f"{k} {v['x']:.1f} m (sideways {v['absy']:.1f}, turn {v['turn']:+.2f})" for k, v in test.items()) +
          f"; {ns} seg: lag {t['lag']:+.2f} rad/seg (wave length {t['wavelength_seg']:.1f} seg), coherence {t['coherence']:.2f}; training {train_s:.0f}s", flush=True)


if __name__ == '__main__':
    check() if sys.argv[1:] == ['check'] else main()
