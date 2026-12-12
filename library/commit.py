"""Two mini skill schools for the shelf (owner 12-08 23:31: "mini skill schools that compound"; LOG 2026-12-08 antennae entries).
Both are trained on synthetic signals only (no arena, no body), as mirror pairs (out = (g(x) - g(mirror x)) / 2: no handedness),
with averaged links and a new point density each batch (owner rule, PR 42). The antenna board (library/antscan.py) stacks them.

COMMIT ("choose and stick to it"): field (side b, strength m) -> arrow x of the output slice = d * min(1, 0.3 + 1.4 hm), where
  hm = max(m, 0.99 hm) is the held strength, d = sign(b) taken at the first tick hm passes 0.04 and kept until hm falls below it.
  Taught on episodes whose side flips half-way and whose strength flickers (as a scanning feeler's touch does): the part must not follow.
OVERRIDE ("a held turn takes over, then hands back"): fields (s, 0), (c, 0) -> s' = clip(s + 2 c, -1, 1): a sum that saturates, so a
  strong held turn wins whatever the seek says. No memory. (v1 taught (1 - |c|) s + c, a product: RMSE .17 in seed 1, LOG; a sum is what
  a volume does well.)

  JOB=commit SEED=1 python library/commit.py      -> library/parts/commit_avg_s1.{pt,json}
  JOB=override SEED=1 python library/commit.py    -> library/parts/override_avg_s1.{pt,json}
  python library/commit.py test NAME              -> the part on its test at 0.5x, 1x, 2x, 3x (jittered), and on longer episodes"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
DECAY, ON = float(os.environ.get('DECAY', '0.99')), 0.04
LEVEL = int(os.environ.get('LEVEL', '1'))                     # LEVEL=0: output the held side only (d), no strength
EASY = float(os.environ.get('EASY', '0'))                      # curriculum: share of episodes with no side flip and no flicker
LR = float(os.environ.get('LR', '0.01')); VTAG = os.environ.get('VTAG', '')
LAYOUT = dict(commit=(['F', 'P', 'P', 'P'], [2]), override=(['F', 'P', 'F'], [1]), hold=(['F', 'P', 'P'], [1]))
CLAY = os.environ.get('CLAY', '')              # commit layout: '' 4 slices; big: 5 slices; two: side and strength in two field slices
if CLAY == 'big': LAYOUT['commit'] = (['F', 'P', 'P', 'P', 'P'], [2])
if CLAY == 'two': LAYOUT['commit'] = (['F', 'P', 'P', 'F'], [1])
HELD = int(os.environ.get('HELD', '0'))           # commit v2: the field's y is the HELD strength (from the hold part), not the raw touch
MS = [0.5, 0.75, 1.0, 2.0, 3.0]
FIELD = int(os.environ.get('FIELD', '0'))   # FIELD=1 (density audit, log 2026-12-12): a library/fieldpart.FieldPart, resampled at every density
M = torch.tensor([-1.0, 1.0])
LATE = int(os.environ.get('LATE', '1'))                      # the target is the teacher one tick late (the port lag, as school.py v3; LOG)
def late(y): return torch.cat([y[:, :LATE], y[:, :y.shape[1] - LATE]], 1) if LATE else y


def commit_teacher(b, m, held=False):
    """b, m [B, T] numpy -> [B, T] (and the held strength hm [B, T] if held)"""
    B, T = b.shape; y = np.zeros((B, T), np.float32); H = np.zeros((B, T), np.float32)
    for i in range(B):
        hm, d = 0.0, 0.0
        for t in range(T):
            hm = max(m[i, t], hm * DECAY)
            if hm < ON: d = 0.0
            elif d == 0.0: d = 1.0 if b[i, t] >= 0 else -1.0
            y[i, t] = (d * min(1.0, 0.3 + 1.4 * hm) if LEVEL else d) if d else 0.0; H[i, t] = hm
    return (y, H) if held else y


def commit_seq(B, T, rng, long=1.0):
    """episodes: strength ramps up to a peak and flickers (on for 2-10 ticks, off for 0-12, like a scanning touch), the side is
    usually clear at onset and flips sign half-way in half the episodes; quiet gaps long enough for the hold to run out (or not)"""
    b = np.zeros((B, T), np.float32); m = np.zeros((B, T), np.float32)
    for i in range(B):
        t = int(rng.integers(0, 40))
        while t < T:
            d = int(rng.integers(10, int(120 * long))); pk = rng.uniform(0.15, 1.0); side = rng.choice([-1.0, 1.0]); easy = rng.random() < EASY; flip = rng.random() < 0.5 and not easy
            mm = np.zeros(d); k = 0
            while k < d:
                on = d if easy else int(rng.integers(2, 11)); mm[k:k + on] = pk * (1.0 if easy else rng.uniform(0.4, 1.0)); k += on + (0 if easy else int(rng.integers(0, 13)))
            mm *= np.minimum(1.0, np.arange(1, d + 1) / max(1, rng.integers(1, 10)))
            bb = side * rng.uniform(0.05, 1.0, d) * (mm > 0)
            if flip: bb[d // 2:] *= -1
            e = min(T, t + d); m[i, t:e] = mm[:e - t]; b[i, t:e] = bb[:e - t]
            t = e + int(rng.integers(20, 400))
    return b, m


def override_seq(B, T, rng):
    import sys as _s
    bugdir = os.path.join(HERE, '..', 'bug')
    if bugdir not in _s.path: _s.path.insert(0, bugdir)
    from cord import line
    s = line(B, T, rng).numpy() * (rng.random((B, 1)) < 0.9)
    c = np.zeros((B, T), np.float32)
    for i in range(B):
        t = int(rng.integers(0, 20))
        while t < T:
            d = int(rng.integers(5, 60)); v = rng.choice([-1, 1]) * rng.uniform(0.3, 1.0)
            c[i, t:t + d] = v * np.minimum(1.0, np.arange(1, min(d, T - t) + 1) / max(1, rng.integers(1, 6))); t += d + int(rng.integers(5, 60))
    return torch.tensor(s, dtype=torch.float32), torch.tensor(c)


def fields(job, x1, x2):
    z = torch.zeros_like(x1)
    if job == 'commit' and CLAY == 'two': return torch.stack([torch.stack([x1, z], -1), torch.stack([x2, z], -1)], 2)   # (side, 0), (strength, 0)
    if job == 'commit': return torch.stack([x1, x2], -1)[:, :, None]                               # one field: (side, strength)
    return torch.stack([torch.stack([x1, z], -1), torch.stack([x2, z], -1)], 2)                       # (s, 0), (c, 0)


def run_pair(st, f, outs, noise=0.0):
    B, T = f.shape[:2]; ff = torch.cat([f, f * M], 0); h = st.zeros(2 * B); out = []
    for t in range(T):
        h, ar = st.step(h, ff[:, t], noise); out.append(ar[:, outs[0], 0])
    o = torch.stack(out, 1); return 0.5 * (o[:B] - o[B:])


def batch(job, B, T, rng, long=1.0):
    if job in ('commit', 'hold'):
        b, m = commit_seq(B, T, rng, long); y, H = commit_teacher(b, m, True)
        if job == 'hold': return torch.stack([torch.tensor(m), torch.zeros(B, T)], -1)[:, :, None], torch.tensor(H)
        return fields(job, torch.tensor(b), torch.tensor(H if HELD else m)), torch.tensor(y)
    s, c = override_seq(B, T, rng); return fields(job, s, c), torch.clamp(s + 2 * c, -1, 1)


def school(job, seed, steps):
    import school as SC, density as DN
    DN.KEEP_HEAR = False; torch.manual_seed(seed); rng = np.random.default_rng(seed + 77); lay, outs = LAYOUT[job]
    if FIELD: import fieldpart as FP
    net = FP.FieldPart(seed) if FIELD else SC.Part(seed); opt = torch.optim.Adam(net.parameters(), lr=LR); hist = []; t0 = time.time(); T = 100 if job == 'override' else 200
    for step in range(1, steps + 1):
        f, y = batch(job, 32, T, rng); y = late(y)
        if FIELD: st = FP.CloudStrip([None if s == 'F' else net for s in lay], float(rng.choice(MS)), rng)
        else: st = DN.DenseStrip([None if s == 'F' else net.part() for s in lay], float(rng.choice(MS)), True, rng)
        out = run_pair(st, f, outs, PT.NOISE); loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'{job} s{seed} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    if FIELD: net.requires_grad_(False)
    p = net if FIELD else net.part(True); sc = test(job, p)
    meta = dict(kind='cell', job=job, seed=seed, pair='mirror pair: out = (g(x) - g(mirror x)) / 2',
                port=dict(slots=lay, out_slices=outs, fields=dict(commit=['(side, held strength)' if HELD else '(side, strength)'], hold=['(strength, 0)'], override=['(s, 0)', '(c, 0)'])[job], outputs=[dict(commit='held turn', hold='held strength', override='steer')[job]]),
                school=dict(script='library/commit.py', env=dict(JOB=job, SEED=seed, STEPS=steps), avg=True, ms=MS,
                            teacher=dict(commit='d * min(1, .3 + 1.4 hm), hm = max(m, decay hm), d = sign(side) at onset, kept while hm >= .04', hold='hm = max(m, decay hm)', override='clip(s + 2 c)')[job], hist=hist),
                scores=sc, ready=sc['m1']['rmse'] <= 0.10, bar='RMSE to the teacher (one tick late) <= 0.10 at 1x')
    meta['school']['env'].update(CLAY=CLAY, DECAY=DECAY, LEVEL=LEVEL, LR=LR, HELD=HELD, EASY=EASY, FIELD=FIELD)
    if FIELD:
        meta.update(field=True, rule='field part: sampled afresh at any density, even field slices, averaged links, schooled at 0.5-3x, jitter 0.05', log='log/2026-12-12 density audit')
        FP.save(f'{job}{VTAG}_field_s{seed}', p, meta); print(f'{job}{VTAG}_field_s{seed}', json.dumps(sc), flush=True)
    else: lib.save(f'{job}{VTAG}_avg_s{seed}', p, meta); print(f'{job}{VTAG}_avg_s{seed}', json.dumps(sc), flush=True)


@torch.no_grad()
def test(job, p):
    import density as DN
    DN.KEEP_HEAR = False; lay, outs = LAYOUT[job]; out = {}
    tests = [('m0.5', 0.5, 1.0), ('m1', 1.0, 1.0), ('m2', 2.0, 1.0), ('m3', 3.0, 1.0)] + ([('m1_long3x', 1.0, 3.0)] if job != 'override' else [])
    for key, m, lg in tests:
        rs, sg = [], []
        for dr in range(2 if m != 1 else 1):
            rng = np.random.default_rng(999 + dr)
            f, y = batch(job, 128, 600, rng, lg); y = late(y)
            if not isinstance(p, dict):   # field part: a fresh even, jittered sample at density m (exact at 1x, as the plain strip)
                import fieldpart as FP; st = FP.CloudStrip([None if s == 'F' else p for s in lay], m, np.random.default_rng(10 * dr + int(10 * m)), 0.0 if m == 1 else None)
            else: st = PT.Strip([None if s == 'F' else p for s in lay]) if m == 1 else DN.DenseStrip([None if s == 'F' else p for s in lay], m, True, np.random.default_rng(10 * dr + int(10 * m)))
            o = run_pair(st, f, outs); e = o[:, 3:] - y[:, 3:]; rs.append(float(torch.sqrt((e ** 2).mean())))
            k = y[:, 3:].abs() > 0.2; sg.append(float(((o[:, 3:] > 0) == (y[:, 3:] > 0))[k].float().mean()))
        out[key] = dict(rmse=round(float(np.mean(rs)), 4), sign=round(float(np.mean(sg)), 4))
    return out


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'test':
        nm = sys.argv[2]; meta = lib.meta(nm)
        if meta.get('field'): import fieldpart as FP; part = FP.load(nm)
        else: part = lib.load(nm)
        print(nm, json.dumps(test(meta['job'], part)))
    else:
        job = os.environ.get('JOB', 'commit'); school(job, int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000' if job == 'override' else '2000')))
