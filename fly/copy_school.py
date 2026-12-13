"""Rung 6 (vision ladder, Director thread, 12-13): fine-tune the shelf FOLLOW cell into the flying fly's rotation copy.
fly.py FLOW=eye_copy COPY=follow runs follow_chain_avg_s<k> (y += (x - y)/5, schooled on bug/cord.line ramps and holds) once every DIV = 10
brain ticks on the fly's own commands; offline it tracks the rotation at corr 0.57-0.78 with gain 0.4-0.56, where the exact leak on the same
clock and inputs reaches 0.93 / 1.0 (log 2026-12-13 rung 6). The fly's commands flicker every update, a regime the cord lines never showed.
School: the same cell, port and teacher (exact leak, one tick late), warm from follow_chain_avg_s<seed>; inputs = the fly's own command
sequences (sin phi0 / CSC_P and dr / CSC_R, DIV-tick means, clipped to [-1, 1]) recorded from calm and gusty flights of the eye_halt fly
(worlds 900-959, never the test worlds 500-509), half of the batches, and cord.line the other half (keep the old skill). Density-averaged
links, 0.5-3x per batch. 1,500 steps, batch 32, 120 updates.
  SEED=1 python fly/copy_school.py -> library/parts/copyrot_avg_s<seed>.{pt,json}, fly/results/copy_school_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
os.environ.setdefault('FLOW', 'eye_halt'); sys.path.insert(0, HERE)
import fly as F, follow_school as FS, port as PT, lib, density as DN, school as SC
from cord import line
torch.set_num_threads(1)
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '1500')); MS = [0.5, 0.75, 1.0, 2.0, 3.0]


def record(worlds, secs=20.0, gust=0.0):
    """the fly's own command sequences, as the copy hears them (DIV-tick means, scaled, clipped), both axes -> list of arrays [n]"""
    seqs = []
    F.GUST = gust
    for wd in worlds:
        b = F.make('exact', 1, 1.0, 'perfect', wd); orig = b.__call__; acc, n, xs = np.zeros(2), 0, []
        def hook(fly, fruit):
            nonlocal acc, n
            u = orig(fly, fruit); dr = (u['phiR'] - u['phiL']) / max(u['phiR'] + u['phiL'], 1e-6)
            acc = acc + np.array([np.sin(u['phi0']) / F.CSC[0], dr / F.CSC[1]]); n += 1
            if n == F.DIV: xs.append(np.clip(acc / n, -1, 1)); acc, n = np.zeros(2), 0
            return u
        F.world(hook, wd, secs); X = np.array(xs); seqs += [X[:, 0], X[:, 1]]
    F.GUST = 0.0
    return seqs


def batch(seqs, B, T, rng):
    out = np.zeros((B, T), np.float32)
    for b in range(B):
        s = seqs[int(rng.integers(len(seqs)))]; i = int(rng.integers(0, len(s) - T)); out[b] = s[i:i + T]
    return torch.tensor(out)


def main():
    t0 = time.time(); rng = np.random.default_rng(SEED + 77)
    seqs = record(range(900, 915)) + record(range(915, 930), gust=0.3); print('recorded', len(seqs), 'sequences', f'{time.time() - t0:.0f}s', flush=True)
    torch.manual_seed(SEED); net = SC.Part(SEED); p0 = lib.load(f'follow_chain_avg_s{SEED}')
    r = torch.clamp(p0['r'], 1e-4, 1 - 1e-4); z = torch.clamp(p0['z'], 1e-4, 1 - 1e-4)
    with torch.no_grad():
        net.r_raw.copy_(torch.log(r / (1 - r))); net.th.copy_(p0['th']); net.z_raw.copy_(torch.log(z / (1 - z)))
        for k in ('B', 'G', 'A', 'base'): getattr(net, k).copy_(p0[k])
    opt = torch.optim.Adam(net.parameters(), lr=0.003); hist = []
    test = record(range(960, 966)) + record(range(966, 972), gust=0.3)
    def fly_score(p, m):
        x = batch(test, 64, 120, np.random.default_rng(5)); y = FS.teacher(x)
        st = DN.DenseStrip([None, p, p], m, True, np.random.default_rng(int(10 * m))); o = FS.run(st, x)
        return float(torch.sqrt(((o[:, FS.WARM:] - y[:, FS.WARM:]) ** 2).mean())), float(torch.sqrt((y[:, FS.WARM:] ** 2).mean()))
    with torch.no_grad(): before = {f'm{m:g}': fly_score(p0, m) for m in (0.5, 1.0, 2.0, 3.0)}
    print('before (rmse, rms of target)', before, flush=True)
    for step in range(1, STEPS + 1):
        m = float(rng.choice(MS)); x = batch(seqs, 32, 120, rng) if rng.random() < 0.5 else line(32, 120, rng)
        st = DN.DenseStrip([None, net.part(), net.part()], m, True, rng); y = FS.teacher(x); o = FS.run(st, x, PT.NOISE)
        loss = ((o[:, FS.WARM:] - y[:, FS.WARM:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'copyrot s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    with torch.no_grad():
        after = {f'm{m:g}': fly_score(p, m) for m in (0.5, 1.0, 2.0, 3.0)}
        cord = {f'm{m:g}': FS.score(p, m, np.random.default_rng(int(10 * m))) for m in (0.5, 1.0, 2.0, 3.0)}
    print('after', after, 'cord', cord, flush=True)
    meta = dict(kind='cell', job='follow', seed=SEED, port=dict(slots=['F', 'P', 'P'], out_slices=[2], fields=['(own command / scale, 0)'], outputs=['own rotation / steady gain'], lag=1),
                school=dict(script='fly/copy_school.py', env=dict(SEED=SEED, STEPS=STEPS), steps=STEPS, start=f'follow_chain_avg_s{SEED}',
                            teacher='leaky follower y += (x - y) / 5, one tick late; inputs: the fly\'s own commands (worlds 900-929) and cord.line'),
                rule='averaged links (divided by density), density 0.5-3x per batch with jitter 0.05', scores=dict(fly_before=before, fly_after=after, cord=cord),
                ready=False, held='rung 6 lead: needs an independent verdict (verification pool) before ready', minutes=round((time.time() - t0) / 60, 1))
    lib.save(f'copyrot_avg_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/copy_school_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
