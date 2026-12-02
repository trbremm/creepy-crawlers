"""GPU version of milli_es.py: the millipede physics (milli.py) and the segment volume (milli_es.SegVolume) rewritten in
torch so that the whole ES population is simulated at once, as one batch, on the GPU (falls back to the CPU).
Same kinds, env vars, fitness and ES as milli_es.py (KIND, SEED, SRC, NSEG, MIX, WAVE, GENS, POP, SIGMA, LR, STEPS, TAG),
plus: DEVICE (cuda if available), EPIS (1; episodes per candidate per generation, each with its own start state),
TESTWORKERS (4), STEER (0; 1 = every candidate is scored on three episodes with command -1, 0, +1: forward - 0.5|sideways| for 0,
and for +-1, with STEERFIT=target: distance travelled - TURNK * |heading change - command * TURNT| (TURNT pi/2
rad per episode, TURNK 10 m per rad); STEERFIT=mult (default since 23:00): distance x max(0, 1 - |heading change -
command x TURNT| / TURNT), so turning in place and going straight both score 0; STEERFIT=gain: distance + TURNW * command * heading (TURNW 4; rewards spinning in place)), COURSE (unset | flat, posts, gaps, mixed, wall, or several comma-separated: every generation draws one of them and a
fresh layout from world.course; the test adds every course kind), REACH (support reach in metres, unset = original rule),
INIT (a run in runs/ to start from instead of the crawler's leg rule), SHAPES (0; 1 = every generation draws a random body shape from shapes.random_shape; the test then adds
every named shape family and 20 held-out random shapes). Training runs in torch; the final test reuses milli_es.score (numpy, CPU processes), so the test numbers are
computed exactly as for the CPU runs. Outputs runs/milli_<kind>_<seed><tag>_gpu.npz and results/....json (suffix _gpu, or _torch when run on the CPU).
Check of equivalence with the numpy code: python milli_torch.py check"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import milli, milli_es, world as world_mod
from crawl import DT, AMAX, VA, VH, LEG
from milli import SEG, WIDTH, BMAX, VB, BELLY_SEG
E = os.environ.get
FOOD_K, EAT_R = milli_es.FOOD_K, milli_es.EAT_R
# FOOD=1 (with DEAD=legs removed during training): fitness = food items eaten + fraction of the way to the next one; the
# command comes from the bearing to the next item (milli_es.food_course). The dreamer (dream.py) reuses this.


def rollout_batch(theta, ns, steps, a0, phi0, stiff=False, alive=None, cmd=0.0, shape=None, heading=False, world=None, reach=None, fell=False, food=None):
    """theta (B, 39); a0, phi0 (B, n) start swing angles and phases. Returns x, y (B,) centroid displacement, belly share (B,)."""
    dev, dt = theta.device, theta.dtype; B = theta.shape[0]; n = 2 * ns; i = torch.arange(n, device=dev)
    side = torch.where(i % 2 == 0, 1.0, -1.0).to(dt); sg = i // 2
    shape = shape or {}; T = lambda k, d: torch.as_tensor(np.full(ns, d, float) if shape.get(k) is None else np.asarray(shape[k], float), dtype=dt, device=dev)
    Ls, Ws, LLs = T('seg_len', SEG), T('width', WIDTH), T('leg_len', LEG)                 # per-segment body shape (milli.Millipede.set_shape)
    if shape.get('legs') is not None: alive = torch.as_tensor(np.repeat(np.asarray(shape['legs'], bool), 2), device=dev) & (torch.ones(n, dtype=torch.bool, device=dev) if alive is None else alive)
    alive = torch.ones(n, dtype=torch.bool, device=dev) if alive is None else alive
    w0 = 2 * np.pi * 1.5 * torch.exp(theta[:, 0]); Fp = theta[:, 1:6]; cw = theta[:, 6:9]; cpsi = theta[:, 9:12]
    W = theta[:, 12:26].reshape(B, 2, 7); Wb = theta[:, 26:39]
    nb = torch.stack([i ^ 1, i - 2, i + 2], 1); ok = (nb >= 0) & (nb < n); nb = torch.where(ok, nb, torch.zeros_like(nb)); ok = (ok & alive[nb]).to(dt)
    a = a0.clone(); h = torch.zeros(B, n, device=dev, dtype=dt); b = torch.zeros(B, ns - 1, device=dev, dtype=dt); phi = phi0.clone()
    pos = torch.zeros(B, 2, device=dev, dtype=dt); th = torch.zeros(B, device=dev, dtype=dt); bel = torch.zeros(B, device=dev, dtype=dt)

    def shape(b):
        psi = torch.cat([torch.zeros(B, 1, device=dev, dtype=dt), torch.cumsum(b, 1)], 1); d = torch.stack([torch.cos(psi), torch.sin(psi)], 2)
        c = torch.cat([torch.zeros(B, 1, 2, device=dev, dtype=dt), -torch.cumsum(Ls[None, :-1, None] / 2 * d[:, :-1] + Ls[None, 1:, None] / 2 * d[:, 1:], 1)], 1)
        return c, psi

    def feet(a, b):
        c, psi = shape(b); ps = psi[:, sg]
        ll, ww = LLs[sg], Ws[sg]; lx, ly = ll * torch.sin(a), side * (ww / 2 + ll * torch.cos(a)); cs, sn = torch.cos(ps), torch.sin(ps)
        return c[:, sg] + torch.stack([cs * lx - sn * ly, sn * lx + cs * ly], 2)

    def centroid(c, pos, th):
        m = c.mean(1); cs, sn = torch.cos(th), torch.sin(th)
        return pos + torch.stack([cs * m[:, 0] - sn * m[:, 1], sn * m[:, 0] + cs * m[:, 1]], 1)

    # --- world (world.py): posts and gaps, the same for every row; support reach (milli.Millipede.reach) ---
    wd = world if (world is not None and not world.empty()) else None
    if wd is not None:
        PO = torch.as_tensor(wd.posts, dtype=dt, device=dev); GA = torch.as_tensor(wd.gaps, dtype=dt, device=dev)
    def to_world(p, pos, th):
        cs, sn = torch.cos(th)[:, None], torch.sin(th)[:, None]
        return pos[:, None, :] + torch.stack([cs * p[..., 0] - sn * p[..., 1], sn * p[..., 0] + cs * p[..., 1]], 2)
    def ground(q):                                                                              # (B, k, 2) world points -> (B, k) bool
        ok_ = torch.ones(q.shape[:2], dtype=torch.bool, device=dev)
        for x0, y0, x1, y1 in GA: ok_ &= ~((q[..., 0] > x0) & (q[..., 0] < x1) & (q[..., 1] > y0) & (q[..., 1] < y1))
        for px, py, pr in PO: ok_ &= ((q[..., 0] - px) ** 2 + (q[..., 1] - py) ** 2) > pr * pr
        return ok_
    def sense(p, hd, rch=1.5, spread=0.5):                                                    # world.World.sense, batched
        out = []
        for sgn_ in (1.0, -1.0):
            aa = hd + sgn_ * spread; tip = torch.stack([torch.cos(aa), torch.sin(aa)], 1)
            dd = PO[None, :, :2] - p[:, None, :]; along = (dd * tip[:, None, :]).sum(2); off = (dd[..., 0] * -tip[:, None, 1] + dd[..., 1] * tip[:, None, 0]).abs()
            act_ = torch.clamp(1 - (along - PO[None, :, 2]) / rch, 0, 1) * ((along > 0) & (off < PO[None, :, 2] + 0.2)).to(dt)
            out.append(act_.max(1).values)
        return torch.stack(out, 1)
    if reach is not None:
        sarc = torch.cat([torch.zeros(1, device=dev, dtype=dt), torch.cumsum((Ls[:-1] + Ls[1:]) / 2, 0)]); near = (sarc[:, None] - sarc[None, :]).abs() <= reach
    def food_progress(fk, pos):                                                              # items eaten + fraction of the way to the next
        tg = FO[rB, fk.clamp(max=FO.shape[1] - 1)]; prev = torch.where(fk[:, None] > 0, FO[rB, (fk - 1).clamp(min=0)], torch.zeros_like(tg))
        gap = torch.sqrt(((tg - prev) ** 2).sum(1)); dist = torch.sqrt(((tg - pos) ** 2).sum(1))
        return fk.to(dt) + torch.clamp(1 - dist / gap, 0, 1)
    if food is not None:                                                                     # food: (K, 2) shared by all rows, or (B, K, 2) one course per row
        FO = torch.as_tensor(np.asarray(food, float), dtype=dt, device=dev); FO = FO[None].expand(B, -1, -1) if FO.dim() == 2 else FO
        fk = torch.zeros(B, dtype=torch.long, device=dev); rB = torch.arange(B, device=dev)
    gm_obs = torch.ones(B, n, device=dev, dtype=dt); fallen = torch.zeros(B, dtype=torch.bool, device=dev); hang = torch.zeros(B, ns, dtype=torch.long, device=dev)
    cmdB = cmd.to(dt) if torch.is_tensor(cmd) else torch.full((B,), float(cmd), device=dev, dtype=dt)   # command per row (steering)
    grip = lambda h: torch.clamp((0.5 - h) / 0.2, 0, 1) * alive.to(dt)
    c0 = centroid(shape(b)[0], pos, th); belly = torch.zeros(B, ns, dtype=torch.bool, device=dev); eye = 1e-6 * torch.eye(3, device=dev, dtype=dt)
    for t in range(steps):
        # --- controller (SegVolume.act) ---
        cmdE = cmdB
        if food is not None:                                                                 # food seeking: steer at the next food item
            tgt = FO[rB, fk.clamp(max=FO.shape[1] - 1)]; err = torch.atan2(tgt[:, 1] - pos[:, 1], tgt[:, 0] - pos[:, 0]) - th
            err = torch.remainder(err + np.pi, 2 * np.pi) - np.pi; cmdE = torch.clamp(err / FOOD_K, -1, 1); cmdB = cmdE
        if theta.shape[1] > 39:                                                              # antennae (milli_es.rollout)
            an = sense(pos, th) if (wd is not None and len(PO)) else torch.zeros(B, 2, device=dev, dtype=dt)
            cmdE = torch.clamp(cmdB + torch.tanh(theta[:, 39] * (an[:, 1] - an[:, 0]) + theta[:, 40] * (an[:, 0] + an[:, 1])), -1, 1)
        g = grip(h) * gm_obs; leg = torch.stack([a / AMAX, h * 2 - 1, g], 2); c_ = cmdE[:, None] * side
        f = torch.cat([leg, belly[:, sg].to(dt)[..., None], c_.expand(B, n)[..., None]], 2)
        coup = (ok * cw[:, None, :] * torch.sin(phi[:, nb] - phi[..., None] - cpsi[:, None, :])).sum(2)
        phi = phi + (w0[:, None] * (1 + torch.tanh(torch.einsum('bnk,bk->bn', f, Fp))) + 2 * np.pi * coup) * DT
        x = torch.cat([torch.cos(phi)[..., None], torch.sin(phi)[..., None], leg, c_.expand(B, n)[..., None], torch.ones(B, n, 1, device=dev, dtype=dt)], 2)
        act = torch.tanh(torch.einsum('bnk,bok->bno', x, W)).clamp(-1, 1)
        cs, sn = torch.cos(phi).reshape(B, ns, 2), torch.sin(phi).reshape(B, ns, 2); bn = b / BMAX
        bp = torch.cat([torch.zeros(B, 1, device=dev, dtype=dt), bn, torch.zeros(B, 1, device=dev, dtype=dt)], 1)
        xb = torch.cat([cs[:, :-1], sn[:, :-1], cs[:, 1:], sn[:, 1:], bn[..., None], bp[:, :-2, None], bp[:, 2:, None],
                        cmdE[:, None, None].expand(B, ns - 1, 1), torch.ones(B, ns - 1, 1, device=dev, dtype=dt)], 2)
        bact = torch.zeros_like(b) if stiff else torch.tanh(torch.einsum('bjk,bk->bj', xb, Wb)).clamp(-1, 1)
        # --- physics (Millipede.step) ---
        a2 = torch.clamp(a + VA * act[..., 0] * DT, -AMAX, AMAX); h2 = torch.clamp(h + VH * act[..., 1] * DT, 0, 1); b2 = torch.clamp(b + VB * bact * DT, -BMAX, BMAX)
        if wd is not None:
            fz = fallen[:, None]; a2 = torch.where(fz, a, a2); h2 = torch.where(fz, h, h2); b2 = torch.where(fz, b, b2)
            gm = ground(to_world(feet(a, b), pos, th)).to(dt); g = grip(h) * gm; gm_obs = gm
        u = (feet(a2, b2) - feet(a, b)) / DT; uc = (shape(b2)[0] - shape(b)[0]) / DT
        p = feet((a + a2) / 2, (b + b2) / 2); c = shape((b + b2) / 2)[0]                     # lever arms at the midpoint shape (milli.py v2)
        gg = (g > 0.5).reshape(B, ns, 2); L, R = gg[..., 0], gg[..., 1]
        if reach is not None: belly = ~((near[None] & L[:, None, :]).any(2) & (near[None] & R[:, None, :]).any(2))
        else:
            win = lambda z: z | torch.nn.functional.pad(z[:, :-1], (1, 0)) | torch.nn.functional.pad(z[:, 1:], (0, 1))
            belly = ~(win(L) & win(R))
        wb = BELLY_SEG * belly.to(dt) * (Ls * Ws / (SEG * WIDTH))[None]
        if wd is not None:
            sgr = ground(to_world(c, pos, th)); wb = wb * sgr.to(dt); hang = torch.where(belly & ~sgr, hang + 1, torch.zeros_like(hang))
            fallen = fallen | (hang * DT > milli.FALL_T).any(1)
            wb = torch.where(fallen[:, None], torch.full_like(wb, 1e6), wb)
        P = torch.cat([p, c], 1); U = torch.cat([u, uc], 1); Wt = torch.cat([g, wb], 1)
        Jp = torch.stack([-P[..., 1], P[..., 0]], 2); A = torch.zeros(B, 3, 3, device=dev, dtype=dt); bb = torch.zeros(B, 3, device=dev, dtype=dt)
        sW = Wt.sum(1); A[:, 0, 0] = A[:, 1, 1] = sW; A[:, 0, 2] = A[:, 2, 0] = (Wt * Jp[..., 0]).sum(1); A[:, 1, 2] = A[:, 2, 1] = (Wt * Jp[..., 1]).sum(1)
        A[:, 2, 2] = (Wt * (Jp ** 2).sum(2)).sum(1); bb[:, :2] = -(Wt[..., None] * U).sum(1); bb[:, 2] = -(Wt * (Jp * U).sum(2)).sum(1)
        v = torch.linalg.solve(A + eye, bb)
        if wd is not None and len(PO):                                                         # posts: one-sided contact for segment centres
            ct, st = torch.cos(th), torch.sin(th); Jc = torch.stack([-c[..., 1], c[..., 0]], 2)
            rig = v[:, None, :2] + v[:, None, 2:3] * Jc; nxt = to_world(shape(b2)[0] + DT * rig, pos, th)
            dd = nxt[:, :, None, :] - PO[None, None, :, :2]; dist = torch.sqrt((dd ** 2).sum(3)) + 1e-9; pen = PO[None, None, :, 2] + world_mod.BODY_R - dist
            depth, kk = pen.max(2); depth = depth.clamp(min=0); hit = depth > 0
            nw = torch.gather(dd / dist[..., None], 2, kk[..., None, None].expand(B, ns, 1, 2))[:, :, 0]
            nh = torch.stack([ct[:, None] * nw[..., 0] + st[:, None] * nw[..., 1], -st[:, None] * nw[..., 0] + ct[:, None] * nw[..., 1]], 2)
            r = torch.stack([nh[..., 0], nh[..., 1], nh[..., 0] * Jc[..., 0] + nh[..., 1] * Jc[..., 1]], 2)          # n^T G
            K = 1e4 * hit.to(dt); push = 0.5 * depth / DT
            A = A + torch.einsum('bk,bki,bkj->bij', K, r, r); bb = bb + torch.einsum('bk,bki->bi', K * (push - (nh * uc).sum(2)), r)
            v = torch.linalg.solve(A + eye, bb)
        w = v[:, 2] * DT; small = w.abs() < 1e-9; ws = torch.where(small, torch.ones_like(w), w)
        s_ = torch.where(small, torch.ones_like(w), torch.sin(ws) / ws); c1 = torch.where(small, torch.zeros_like(w), (1 - torch.cos(ws)) / ws)
        dx, dy = DT * (s_ * v[:, 0] - c1 * v[:, 1]), DT * (c1 * v[:, 0] + s_ * v[:, 1]); ct, st = torch.cos(th), torch.sin(th)
        pos = pos + torch.stack([ct * dx - st * dy, st * dx + ct * dy], 1); th = th + w                   # exact rigid-motion update (milli.py v2)
        a, h, b = a2, h2, b2; bel = bel + belly.to(dt).mean(1)
        if food is not None: fk = fk + (((pos - tgt) ** 2).sum(1) < EAT_R ** 2).long()
    d = centroid(shape(b)[0], pos, th) - c0
    out = (d[:, 0], d[:, 1], bel / steps) + ((th,) if heading else ()) + ((fallen,) if fell else ()) + ((fk, food_progress(fk, pos)) if food is not None else ())
    return out


def check():
    """Same weights and start state in numpy (milli_es.rollout) and torch: the trajectories should agree to float precision."""
    th = milli_es.SegVolume().init(np.random.default_rng(0), milli_es.load_leg('crawl_leg_6_2'))
    th[26:] = np.random.default_rng(1).standard_normal(13) * 0.5
    for ns, stiff in ((10, False), (16, True)):
        seed = 200_003; env = milli.Millipede(ns); env.reset(seed); a0 = env.a.copy(); phi0 = np.random.default_rng(seed + 1).uniform(0, 2 * np.pi, 2 * ns)
        r = milli_es.rollout(th, seed, ns, 300, stiff=stiff)
        T = lambda z: torch.tensor(np.asarray(z)[None], dtype=torch.float64)
        x, y, bel = rollout_batch(T(th), ns, 300, T(a0), T(phi0), stiff=stiff)
        print(f'{ns} seg stiff={stiff}: numpy x {r["x"]:.6f} y {r["y"]:.6f} belly {r["belly"]:.4f} | torch x {x.item():.6f} y {y.item():.6f} belly {bel.item():.4f}')


def main():
    import multiprocessing as mp
    dev = torch.device(E('DEVICE', 'cuda' if torch.cuda.is_available() else 'cpu')); dt = torch.float32
    kind, seed, gens, pop = E('KIND', 'bend'), int(E('SEED', '1')), int(E('GENS', '100')), int(E('POP', '64'))
    sigma, lr, ns, steps, tag, epis = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), int(E('NSEG', '10')), int(E('STEPS', '300')), E('TAG', ''), int(E('EPIS', '1'))
    wave = [int(q) for q in E('WAVE', '').split(',') if q]; mix = int(E('MIX', '0')); shp = int(E('SHAPES', '0'))
    steer, turnw = int(E('STEER', '0')), float(E('TURNW', '4'))
    foodt = int(E('FOOD', '0')); fdead = [int(q) for q in E('DEAD', '').split(',') if q]
    courses = [q for q in E('COURSE', '').split(',') if q]; reach = float(E('REACH')) if E('REACH') else None; init = E('INIT', '')
    sfit, turnt, turnk = E('STEERFIT', 'mult'), float(E('TURNT', str(np.pi / 2))), float(E('TURNK', '10'))
    if steer: epis = 3
    import shapes
    tag = ('_food' if foodt else '') + ('_course' if courses else '') + ('_steer' if steer else '') + ('_shapes' if shp else '') + ('_mix' if mix else '') + ('_wave' if wave else '') + tag + ('_gpu' if dev.type == 'cuda' else '_torch'); src = E('SRC', milli_es.SRC.get(seed, 'crawl_leg_6_1'))
    rng = np.random.default_rng(seed); ctrl = milli_es.SegVolume(); theta = ctrl.init(rng, None if kind == 'scratch' else milli_es.load_leg(src))
    if init: theta = np.load(f'{HERE}/runs/{init}.npz')['theta'].copy()
    ant = int(E('ANT', '0'))
    if ant and len(theta) == 39: theta = np.concatenate([theta, [float(E('ANT0', '0')), float(E('ANT1', '0'))]])
    stiff = kind in ('frozen', 'stiff') or (kind == 'antenna' and bool(np.load(f'{HERE}/runs/{init}.npz')['stiff']))
    mask = np.zeros(len(theta), bool)
    if kind == 'bend': mask[26:] = True
    elif kind in ('tune', 'scratch'): mask[:] = True
    elif kind == 'stiff': mask[:26] = True
    if wave: mask[10:12] = False
    if ant: mask[39:] = True
    if kind == 'antenna': mask[:39] = False                                                    # only the 2 antenna weights are trained
    if kind == 'frozen': gens = 0
    name = f'milli_{kind}_{seed}{tag}'; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    cfg = dict(kind=kind, seed=seed, src=None if kind == 'scratch' else src, gens=gens, pop=pop, sigma=sigma, lr=lr, nseg=ns, mix=mix, steps=steps,
               ntrained=int(mask.sum()), stiff=stiff, wave=wave, shapes=shp, courses=courses, antennae=ant, food=foodt, dead=fdead, reach=reach, init=init or None, steer=steer, turnw=turnw, steerfit=sfit, turn_target=turnt, turnk=turnk, epis=epis, device=str(dev),
               gpu=torch.cuda.get_device_name(0) if dev.type == 'cuda' else None); print(json.dumps(cfg), flush=True)
    nt = int(mask.sum()); m, v, b1, b2, hist, t0 = np.zeros(nt), np.zeros(nt), 0.9, 0.999, [], time.time()
    pool = mp.Pool(int(E('TESTWORKERS', '4')))
    for gen in range(gens):
        if gen % 20 == 0:
            s = milli_es.score(pool, theta, steps, ns, stiff=stiff, seeds=range(100_000, 100_005)); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  forward {s['x']:6.2f} m  sideways {s['absy']:5.2f}  belly down {s['belly']:4.0%}  {time.time() - t0:4.0f}s", flush=True)
        eps = rng.standard_normal((pop // 2, nt)); full = np.tile(theta, (pop, 1)); full[:, mask] += sigma * np.concatenate([eps, -eps])
        gseed = seed * 1_000_000 + gen; nsg = int(np.random.default_rng(gseed + 5).choice([6, 10, 14])) if mix else ns
        if wave:
            kw = int(np.random.default_rng(gseed + 7).choice(wave)); full[:, 10], full[:, 11] = -2 * np.pi / kw, 2 * np.pi / kw
        body = shapes.random_shape(np.random.default_rng(gseed + 9), nsg) if shp else None
        crs = np.random.default_rng(gseed + 11); wld = world_mod.course(str(crs.choice(courses)), crs) if courses else None
        n = 2 * nsg; g_rng = np.random.default_rng(gseed); a0 = g_rng.uniform(-0.1, 0.1, (epis, n)); phi0 = g_rng.uniform(0, 2 * np.pi, (epis, n))
        th_t = torch.tensor(np.repeat(full, epis, 0), dtype=dt, device=dev)                     # (pop * epis, 39); episodes share start states across candidates
        if foodt:                                                                              # FOOD=1: score = food eaten + progress to the next
            fd = milli_es.food_course(np.random.default_rng(gseed + 13)); al = torch.ones(n, dtype=torch.bool, device=dev); al[fdead] = False
            out_ = rollout_batch(th_t, nsg, steps, torch.tensor(np.tile(a0, (pop, 1)), dtype=dt, device=dev), torch.tensor(np.tile(phi0, (pop, 1)), dtype=dt, device=dev),
                                 stiff=stiff, alive=al, food=fd, reach=reach)
            F = out_[-1].reshape(pop, epis).mean(1).cpu().numpy()
        cm = torch.tensor(np.tile([-1.0, 0.0, 1.0] if steer else [0.0] * epis, pop), dtype=dt, device=dev)
        if not foodt: x, y, _, hd = rollout_batch(th_t, nsg, steps, torch.tensor(np.tile(a0, (pop, 1)), dtype=dt, device=dev), torch.tensor(np.tile(phi0, (pop, 1)), dtype=dt, device=dev),
                                    stiff=stiff, shape=body, cmd=cm, heading=True, world=wld, reach=reach)
        if not foodt: fit = torch.where(cm == 0, x - 0.5 * y.abs(), torch.sqrt(x ** 2 + y ** 2) + turnw * cm * hd if sfit == 'gain' else torch.sqrt(x ** 2 + y ** 2) - turnk * (hd - cm * turnt).abs() if sfit == 'target' else torch.sqrt(x ** 2 + y ** 2) * torch.clamp(1 - (hd - cm * turnt).abs() / turnt, min=0))
        if not foodt: F = fit.reshape(pop, epis).mean(1).cpu().numpy()
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta.copy(); theta[mask] += lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    train_s = time.time() - t0
    test = {}
    for L in (4, 6, 10, 16, 24, 40): test[f'{L}_seg'] = milli_es.score(pool, theta, steps, L, stiff=stiff, stats=True)
    lost = [milli_es.score(pool, theta, steps, ns, dead=(j,), stiff=stiff, seeds=range(200_000, 200_005)) for j in range(0, 2 * ns, 3)]
    test['one_leg_removed'] = dict(x=float(np.mean([q['x'] for q in lost])), x_each=[q['x'] for q in lost], absy=float(np.mean([q['absy'] for q in lost])), legs=list(range(0, 2 * ns, 3)))
    for kw in (sorted(set(wave) | {12}) if wave else ()):
        th = theta.copy(); th[10], th[11] = -2 * np.pi / kw, 2 * np.pi / kw; test[f'wave_{kw}'] = milli_es.score(pool, th, steps, ns, stiff=stiff, stats=True)
    for c in ((-1.0, -0.5, 0.5, 1.0) if steer else (-1.0, 1.0)): test[f'cmd_{c:+.1f}' if steer else f'cmd_{c:+.0f}'] = milli_es.score(pool, theta, steps, ns, cmd=c, stiff=stiff, seeds=range(200_000, 200_010))
    if courses or E('COURSETEST', '0') == '1':
        for ck in ('flat', 'posts', 'gaps', 'mixed', 'wall'): test[f'course_{ck}'] = milli_es.score(pool, theta, steps, ns, stiff=stiff, course=ck, reach=reach, seeds=range(200_000, 200_020))
    if shp or E('SHAPETEST', '0') == '1':
        for fam in shapes.FAMILIES: test[f'shape_{fam}'] = milli_es.score(pool, theta, steps, ns, stiff=stiff, shape=shapes.family(fam, ns), seeds=range(200_000, 200_010))
        rs = [milli_es.score(pool, theta, steps, ns, stiff=stiff, shape=shapes.random_shape(np.random.default_rng(900_000 + j), ns), seeds=range(200_000, 200_004)) for j in range(20)]
        test['shape_random_heldout'] = dict(x=float(np.mean([q['x'] for q in rs])), x_each=[q['x'] for q in rs], belly=float(np.mean([q['belly'] for q in rs])))
    pool.close()
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind, nseg=ns, stiff=stiff)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0), train_seconds=round(train_s)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    t = test['10_seg']
    print(f"--- {name}: " + '; '.join(f"{k} {v['x']:.1f} m" for k, v in test.items()) +
          f"; 10 seg: belly {t['belly']:.0%}, lag {t['lag']:+.2f} rad/seg (wavelength {t['wavelength_seg']:.1f} seg), L/R {t['opp']:+.2f}, duty {t['duty']:.2f}, bend {t['bend_amp']:.2f}; training {train_s:.0f}s, total {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    check() if sys.argv[1:] == ['check'] else main()
