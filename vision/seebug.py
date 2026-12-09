"""The seeing bug (vision/PLAN.md, first steps 4): the trained volume bug (bug/bug.py: clock, wave, cord, legs) with its two hand-computed
food eyes and seek part replaced by a FOOD EYE RING -> bearing part -> steer part.
Eye ring: N ommatidia round the head (phi = 0 straight ahead, + left), b_i = max over food of (1 - distance / SEE) * exp(-dphi^2 / (2 acc^2)),
acc = half a spacing (as in the bearing school). It sees all round, also behind; the old two eyes saw only in front (45 deg left/right).
Ports: eye ring read-outs -> arrow (geometric, eye.arrow) -> steer part's two input channels -> its read-out replaces the seek line
(the cord takes it on the next tick, as before). Nothing is trained here.
  python seebug.py arena           -> results/seebug_arena<OUT>.json   (env: NSS=4,8 WORLDS=30 SECS=60 N=12 BUGS=2222,3333,3111)
Conditions: old (the bug with its own seek part, seeds as BUGS), see<b> (same wave/cord/leg seeds; bearing seed b, steer seed b),
see<b>_N<n> (the same bearing part on an eye of n ommatidia),
seeA<b>[_N<n>][_m<d>][_c<cal>] (the bearing eye trained under the averaging rule, chiasm.py mirpair, at point density d;
cal = cal (probe gain) | norm | norm05 (shelf normalizer cell)), teacher (all hand rules, as bug.py)."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'bug'))
import eye as E, steer as ST
import bug as BG
V = E.V
SEE = 15.0
BSUF = os.environ.get('BSUF', '_mir')   # bearing v3: the mirror-paired eye


def ring_eyes(head, th, food, N):
    d = food - head; dist = np.hypot(d[:, 0], d[:, 1]); ang = np.arctan2(d[:, 1], d[:, 0]) - th; ph = 2 * np.pi * np.arange(N) / N; acc = 0.5 * 2 * np.pi / N
    dd = np.remainder(ph[None] - ang[:, None] + np.pi, 2 * np.pi) - np.pi
    return (np.clip(1 - dist / SEE, 0, None)[:, None] * np.exp(-dd ** 2 / (2 * acc ** 2))).max(0)


class Seer:
    def __init__(self, bseed, sseed, N=12):
        p = E.load(f'bearing_s{bseed}{BSUF}', bseed); self.N = N; self.mi = E.mirror_idx(N)
        self.eye = V.Ribbon([p], [0] * N, loop=True); self.eyem = V.Ribbon([p], [0] * N, loop=True); self.st = V.Ribbon([ST.load(sseed)], [0] * ST.NSLICE); self.m = torch.zeros(1, 2); self.s = 0.0

    @torch.no_grad()
    def step(self, b):
        x = torch.tensor(b, dtype=torch.float32)[None, :, None]
        o = 0.5 * (self.eye.step(x)[..., 0] + self.eyem.step(x[:, self.mi])[..., 0][:, self.mi])     # mirror-paired eye (bearing v3)
        self.s = float(self.st.step(self.m[:, None].expand(1, ST.NSLICE, 2))[0, -1, 0]); self.m = E.arrow(o)   # steer hears last tick's arrow
        return self.s


class SeerA:
    """the bearing eye trained under the averaging rule (chiasm.py ARM=mirpair, weights chi_mirpair_s<b>): one density-averaged ring run
    mirror-paired (stack.Stack at density M, jittered when M != 1), arrow -> the same steer part as Seer"""
    def __init__(self, bseed, sseed, N=12, m=1.0, cal=''):
        """cal '': raw arrow. 'cal': the sleep-probe idea (library/calib.py, fly EYECAL): show this eye one full-strength blob at 24 bearings,
        and divide its arrow by the mean length (one scalar per eye, no teacher). 'norm' / 'norm05': the arrow goes through the shelf
        normalizer cell (fly/normcell.py; norm_avg_s<b> / norm_e05_avg_s<b>), unit length, one more tick."""
        import stack as SK
        p = E.load(f'chi_mirpair_s{bseed}', bseed); self.N = N; self.mi = E.mirror_idx(N)
        self.eye = SK.Stack([p], N, m, np.random.default_rng(bseed)); self.state = self.eye.init(2)
        self.st = V.Ribbon([ST.load(sseed)], [0] * ST.NSLICE); self.m = torch.zeros(1, 2); self.s = 0.0; self.gain = 1.0; self.cell = None
        if cal == 'cal': self.gain = 1.0 / self.probe()
        elif cal.startswith('norm'):
            sys.path.insert(0, os.path.join(HERE, '..', 'library')); import density as DN, lib
            part = lib.load(('norm_e05_avg_s%d' if cal == 'norm05' else 'norm_avg_s%d') % bseed)
            self.cell = DN.DenseStrip([None, part, part], m, True, np.random.default_rng(bseed + 7)); self.ch = self.cell.zeros(1)

    @torch.no_grad()
    def probe(self):
        ph = E.phis(self.N); acc = 0.5 * 2 * math.pi / self.N; L = []
        for k in range(24):
            c = 2 * math.pi * k / 24; d = torch.remainder(ph - c + math.pi, 2 * math.pi) - math.pi; b = torch.exp(-d ** 2 / (2 * acc ** 2))
            x = b[None, :, None].expand(2, self.N, 1).clone(); x[1] = x[1][self.mi]; st = self.eye.init(2)
            for t in range(60): o, st = self.eye.step(x, st)
            o = o[:, 0]; L.append(float(E.arrow(0.5 * (o[0:1] + o[1:2][:, self.mi])).norm()))
        return float(np.mean(L))

    @torch.no_grad()
    def step(self, b):
        x = torch.tensor(b, dtype=torch.float32)[None, :, None]; x = torch.cat([x, x[:, self.mi]], 0)   # the scene and its reflection
        o, self.state = self.eye.step(x, self.state); o = o[:, 0]; o = 0.5 * (o[0:1] + o[1:2][:, self.mi])
        self.s = float(self.st.step(self.m[:, None].expand(1, ST.NSLICE, 2))[0, -1, 0]); a = E.arrow(o) * self.gain
        if self.cell is not None: self.ch, ar = self.cell.step(self.ch, a[:, None]); a = ar[:, 1]
        self.m = a
        return self.s


@torch.no_grad()
def day(brain, seer, ns, world_seed, track=False):
    M, C = BG.M, BG.C; rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = BG.new_food(rng, BG.NFOOD); eaten = 0; path = []; cur = [0.0]
    if seer is not None: brain.steer = lambda t: cur[0]
    for t in range(int(BG.SECS / C.DT)):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = BG.SK.eyes(head, e.th, food)
        if seer is not None: cur[0] = seer.step(ring_eyes(head, e.th, food, seer.N))
        act, s0 = brain.step(eye, e.a, e.h, e.side, e.sg); *_, info = e.step(act)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = BG.new_food(rng, int(hit.sum()))
        if track and t % 10 == 0: path.append([float(head[0]), float(head[1]), float(e.th), float(s0)])
    out = dict(eaten=eaten, dist=float(np.hypot(info['x'], info['y'])))
    if track: out['path'] = path
    return out


def arena():
    nss = [int(x) for x in os.environ.get('NSS', '4,8').split(',')]; worlds = int(os.environ.get('WORLDS', '30'))
    bugs = os.environ.get('BUGS', '2222,3333,3111').split(','); conds = os.environ.get('CONDS', 'old,see1,see2,see3,teacher').split(',')
    res = []; t0 = time.time()
    for ns in nss:
        for cond in conds:
            for bug in (bugs if cond != 'teacher' else ['-']):
                for w in range(worlds):
                    if cond == 'teacher': b, seer = BG.make(1, ns, hand=('seek', 'cord', 'clock', 'wave', 'leg')), None
                    else:
                        b = BG.make(None, ns, mix=dict(zip(('wave', 'cord', 'leg', 'seek'), map(int, bug)))); seer = None
                        if cond.startswith('seeA'):     # seeA<b>[_N<n>][_m<density>]: the averaged eye
                            sd = int(cond[4]); N = int(cond.split('_N')[1].split('_')[0]) if '_N' in cond else 12
                            mm = float(cond.split('_m')[1].split('_')[0]) if '_m' in cond else 1.0
                            cal = cond.split('_c')[1] if '_c' in cond else ''; seer = SeerA(sd, sd, N, mm, cal)
                        elif cond.startswith('see'):
                            sd = int(cond[3]); N = int(cond.split('_N')[1]) if '_N' in cond else 12; seer = Seer(sd, sd, N)
                    r = day(b, seer, ns, 100000 + w); res.append(dict(ns=ns, cond=cond, bug=bug, world=w, **r))
                e = [r['eaten'] for r in res if r['ns'] == ns and r['cond'] == cond and r['bug'] == bug]
                print(f'ns {ns} {cond:10s} bug {bug}: food mean {np.mean(e):.2f} (sd {np.std(e):.2f}, {len(e)} worlds) {time.time() - t0:.0f}s', flush=True)
    fn = f'{HERE}/results/seebug_arena{os.environ.get("OUT", "")}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1)


if __name__ == '__main__':
    arena()
