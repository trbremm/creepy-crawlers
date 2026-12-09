"""GAP school (spider/PLAN.md; thread "Replace hand-written rules with trained skills", 2026-12-09): a ring part that replaces the web's last
radius hand rule (web.Spider.pick_gap: "the middle of the widest gap between the radii", and the stop "widest gap under GAPMAX").

The hub's touch ring: N columns round the spider at the hub (column i at body angle phi_i = 2 pi i / N), each column feels the radii as
touch t_i = 0.8 max_r exp(-dphi^2 / (2 acc^2)), acc half a column (as web.beacon_eye). One column = [F, P] on the standard port: the field
slice is written (t_i, 0); the part slice's arrow x is the column's output o_i. The ring is closed (port.Strip(loop=True)), one shared part.
The GAP ring's answer is the field-port arrow over the ring, m = (2/N) sum_i o_i (cos phi_i, sin phi_i), read from the columns' places
(no trained read-out). Target (v2, TARGET=bump): a bump of height a at g, 0.6 column wide, read by its ring arrow (v1 TARGET=cos: o_i = a cos(phi_i - g);
its arrows came out 4-8x too short at step 500, LOG 2026-12-09 07:47):
  g = the middle of the widest gap; a = 0.8 min(1, w / 120 deg) with w that gap's width, so the arrow's LENGTH says whether a gap is still
  wide enough to need a radius (web.GAPMAX 36 deg <-> a = 0.24), and its direction says where.
Ties: every gap at least TIE x the widest is a right answer (loss = the smallest over them), since a ring that has no "ahead" cannot know the
hand rule's tie-break. Scenes: 1-14 radii, uniform or laid like a web (widest-gap fill with jitter) or clumped; 3 scenes per sequence, 40
ticks each, state carried over (the part must follow its current input); loss on the last SCORE ticks of each scene.
Averaged links at mixed density per batch (0.5-3x, jitter 0.05; library/density.DenseStrip(norm=True, loop=True)); ring sizes N in NS.
  SEED=1 python spider/gap_school.py -> library/parts/gap_avg_s<seed>.{pt,json}, spider/results/gap_school_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); sys.path.insert(0, HERE); sys.path.insert(0, LIB)
import port as PT, lib, density as DN
import school as SC
VIS = os.path.join(HERE, '..', 'vision')
if VIS not in sys.path: sys.path.insert(0, VIS)
import eye as EYE
torch.set_num_threads(int(os.environ.get('THREADS', '1'))); DN.KEEP_HEAR = False
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000'))
LAYV = os.environ.get('LAYV', 'FP'); COL = list(LAYV)                 # slices per column: 'FP' or 'FPP' (output = the first P)
OUT = COL.index('P')
NS = [int(v) for v in os.environ.get('NS', '12,16,20').split(',')]
MS = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]
KMIN, KMAX = int(os.environ.get('KMIN', '1')), int(os.environ.get('KMAX', '14'))     # radii per scene
ARCH = os.environ.get('ARCH', 'port')                                  # v4 'eye': the vision eye's ring part (trained input gain and read-out per
                                                                      # point, vision/stack.Stack with averaged links), the kind that learned
                                                                      # "the brighter of two blobs" (bearing school); 'port': [F, P] columns
TSC, SCORE, NSC, BATCH, TIE = 40, 15, 3, 24, 0.9
AMAX, WSAT = 0.8, 2 * math.pi / 3
TARGET = os.environ.get('TARGET', 'bump')                              # v2 'bump': light the widest gap's middle; v1 'cos': the port pattern over the ring
HUB = int(os.environ.get('HUB', '1'))                                  # v3: the wheel. Each column's field slice also carries (as y) the hub: the
                                                                      # mean of all column outputs one tick earlier (the web's hub joins every radius)
TAG = os.environ.get('TAG', ('' if HUB else '_v2') if TARGET == 'bump' else '_v1')
SIG = 0.6                                                             # bump width (columns)


def touch(dirs, N):
    """dirs: list of radius angles (body frame) -> touch per column [N]"""
    ph = 2 * np.pi * np.arange(N) / N; acc = 0.5 * 2 * np.pi / N
    if len(dirs) == 0: return np.zeros(N)
    dd = np.remainder(ph[None] - np.asarray(dirs)[:, None] + np.pi, 2 * np.pi) - np.pi; return 0.8 * np.exp(-dd ** 2 / (2 * acc ** 2)).max(0)


def gaps(dirs):
    """-> (centres, widths) of every gap between the radii (one radius: the whole circle, centred opposite)"""
    a = np.sort(np.remainder(dirs, 2 * np.pi)); w = np.diff(np.concatenate([a, a[:1] + 2 * np.pi])); return a + w / 2, w


def amp(w): return AMAX * min(1.0, w / WSAT)


def answers(dirs):
    """every right answer as an arrow (a cos g, a sin g): the widest gap and any within TIE of it"""
    c, w = gaps(dirs); k = np.where(w >= TIE * w.max())[0]; a = amp(w.max())
    return [(a * math.cos(c[i]), a * math.sin(c[i])) for i in k]


def patterns(cands, N):
    """right answers [k, 2] (a cos g, a sin g) -> column patterns [k, N]: v1 the port pattern a cos(phi - g); v2 a bump of height a at g"""
    ph = 2 * math.pi * torch.arange(N) / N
    if TARGET == 'cos': return cands[:, :1] * torch.cos(ph)[None] + cands[:, 1:] * torch.sin(ph)[None]
    a = torch.hypot(cands[:, 0], cands[:, 1]); g = torch.atan2(cands[:, 1], cands[:, 0])
    d = torch.remainder(ph[None] - g[:, None] + math.pi, 2 * math.pi) - math.pi; return a[:, None] * torch.exp(-(d / (2 * math.pi / N)) ** 2 / (2 * SIG ** 2))


def unit_len(N):
    """ring-arrow length of the target pattern with a = 1 (v1: 1; v2: the bump's arrow, about the same at every g)"""
    return float(torch.hypot(*arrow(patterns(torch.tensor([[1.0, 0.0]]), N))[0]))


def decode(m, N):
    """ring arrow -> (direction g, strength a on the target's scale)"""
    return math.atan2(float(m[1]), float(m[0])), float(math.hypot(float(m[0]), float(m[1]))) / unit_len(N)


def scene(rng):
    """radius angles for one hub visit: uniform, web-like (fill the widest gap, jittered), or clumped"""
    k = int(rng.integers(KMIN, KMAX + 1)); kind = rng.random()
    if kind < 0.35: return list(rng.uniform(0, 2 * np.pi, k))
    if kind < 0.8:
        d = [rng.uniform(0, 2 * np.pi)]
        for _ in range(k - 1):
            c, w = gaps(d); i = int(np.argmax(w)); d.append(c[i] + rng.normal(0, 0.25 * w[i]))
        if rng.random() < 0.5 and len(d) > 2: d.pop(int(rng.integers(len(d))))    # a missing radius: one gap twice the others
        return d
    n = int(rng.integers(1, 4)); cs = rng.uniform(0, 2 * np.pi, n); return [cs[int(rng.integers(n))] + rng.normal(0, 0.4) for _ in range(k)]


def batch(B, N, rng):
    """-> touch [B, T, N], targets: per sequence, per scene, a list of right arrows"""
    X = np.zeros((B, NSC * TSC, N), np.float32); Y = []
    for b in range(B):
        ys = []
        for j in range(NSC):
            d = scene(rng); X[b, j * TSC:(j + 1) * TSC] = touch(d, N); ys.append(answers(d))
        Y.append(ys)
    return torch.tensor(X), Y


def slots_for(p, N): return [None if c == 'F' else p for c in COL] * N


def strip(p, N, m=1.0, rng=None, plain=False):
    if ARCH == 'eye':
        import stack as SKV
        return SKV.Stack([p], N, m, rng or np.random.default_rng(0), jitter=(m != 1))
    if plain or (m == 1.0 and rng is None): return PT.Strip(slots_for(p, N), loop=True)
    return DN.DenseStrip(slots_for(p, N), m, True, rng, loop=True)


def run(st, X, N, noise=0.0):
    """X [B, T, N] touch -> column outputs [B, T, N]"""
    if ARCH == 'eye': return st.run(X[..., None], noise)[:, :, 0]
    B, T, _ = X.shape; h = st.zeros(B); out = []; L = len(COL); hub = torch.zeros(B, 1)
    for t in range(T):
        f = torch.stack([X[:, t], hub.expand(B, N) if HUB else torch.zeros_like(X[:, t])], -1)   # [B, N, 2], one field slice per column
        h, ar = st.step(h, f, noise); o = ar[:, OUT::L, 0]; out.append(o); hub = o.mean(1, keepdim=True)
    return torch.stack(out, 1)


def arrow(o):
    N = o.shape[-1]; ph = 2 * math.pi * torch.arange(N) / N
    return torch.stack([(o * torch.cos(ph)).sum(-1), (o * torch.sin(ph)).sum(-1)], -1) * (2.0 / N)


def loss_fn(o, Y, N):
    """o [B, T, N]; pattern loss against the nearest right answer, per scene, on its last SCORE ticks"""
    tot = 0.0
    for j in range(NSC):
        oj = o[:, (j + 1) * TSC - SCORE:(j + 1) * TSC]                         # [B, SCORE, N]
        for b in range(o.shape[0]):
            cands = torch.tensor(Y[b][j], dtype=torch.float32)               # [k, 2]
            pat = patterns(cands, N)                                          # [k, N]
            tot = tot + ((oj[b][None] - pat[:, None]) ** 2).mean((1, 2)).min()
    return tot / (NSC * o.shape[0])


@torch.no_grad()
def score(p, N, m, rng, B=64, seqs_seed=0):
    """angle error to the nearest right answer (deg), share within 15 deg, length error, and the stop call (length < 0.24 vs widest < 36 deg)"""
    r2 = np.random.default_rng(seqs_seed); X, Y = batch(B, N, r2); st = strip(p, N, m, rng, plain=(m == 1.0))
    o = run(st, X, N); errs, lerr, stop_ok = [], [], []
    for j in range(NSC):
        mv = arrow(o[:, (j + 1) * TSC - SCORE:(j + 1) * TSC].mean(1))
        for b in range(B):
            c = np.array(Y[b][j]); g = np.arctan2(c[:, 1], c[:, 0]); a_t = float(np.hypot(*c[0])); ang, a = decode(mv[b], N)
            e = np.abs(np.remainder(g - ang + np.pi, 2 * np.pi) - np.pi).min()
            errs.append(math.degrees(e)); lerr.append(abs(a - a_t)); stop_ok.append((a < 0.24) == (a_t < 0.24))
    errs = np.array(errs); return dict(ang_med=float(np.median(errs)), within15=float((errs < 15).mean()), within30=float((errs < 30).mean()),
                                        len_err=float(np.mean(lerr)), stop_ok=float(np.mean(stop_ok)))


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 11); net = EYE.Part(SEED) if ARCH == 'eye' else SC.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01)
    t0 = time.time(); hist = []
    for step in range(1, STEPS + 1):
        N = int(rng.choice(NS)); m = float(rng.choice(MS)); X, Y = batch(BATCH, N, rng)
        st = strip(net.params(), N, m, rng) if ARCH == 'eye' else DN.DenseStrip(slots_for(net.part(), N), m, True, rng, loop=True)
        o = run(st, X, N, PT.NOISE); loss = loss_fn(o, Y, N)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, N=N, m=m, loss=round(loss.item(), 5))); print(f'gap s{SEED} step {step} N {N} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
        if step % 500 == 0: lib.save(f'gap{TAG}_avg_s{SEED}', net.params(True) if ARCH == 'eye' else net.part(True), dict(kind='ring', job='gap', seed=SEED, note=f'checkpoint step {step}'))
    p = net.params(True) if ARCH == 'eye' else net.part(True); sc = {}
    for N in (12, 16, 24, 32):
        for m in (0.5, 1.0, 2.0, 3.0):
            if N != 16 and m != 1.0: continue
            sc[f'N{N}_m{m:g}'] = score(p, N, m, np.random.default_rng(int(100 * m) + N), seqs_seed=4242 + N)
            print(f'gap s{SEED} test N {N} m {m}: {sc[f"N{N}_m{m:g}"]}', flush=True)
    meta = dict(kind='ring', job='gap', seed=SEED,
                port=dict(slots=COL, out_slices=[OUT], loop=True, fields=['touch per column (radius felt at the hub, 0.8 exp(-dphi^2/2acc^2))'],
                          outputs=['column output o_i = arrow x of its P slice; the answer is the ring arrow (2/N) sum o_i (cos phi_i, sin phi_i)']),
                school=dict(script='spider/gap_school.py', env=dict(SEED=SEED, STEPS=STEPS, LAYV=LAYV, NS=NS, MS=MS, TAG=TAG), scenes=f'{NSC} x {TSC} ticks, state carried'),
                rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05, ring sizes ' + ','.join(map(str, NS)),
                scores=sc, ready=None, bar='closed loop: radii on 10 fresh frames as even as the hand pick (spider/gap_eval.py)', minutes=round((time.time() - t0) / 60, 1))
    lib.save(f'gap{TAG}_avg_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/gap_school{TAG}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
