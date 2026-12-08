"""The bug: a millipede body (walk/milli.py) whose whole controller is trained volume parts joined through ports (LOG 2026-12-08 06:05).
  python bug.py clock                 -> results/clock.json      (the wave part closed into a ring: does it keep time on its own?)
  python bug.py arena                 -> results/arena*.json     (food arena: bugs of trained parts against baselines, 4/5/6/8 segments)
Parts (all frozen here; nothing is trained in this file):
  clock  ring of RING slices of the wave part (gait.py `invert`), kicked once at birth; read-out of slice 0 is the clock line
  wave   gait.py `invert` part, one slice per segment, two pieces joined through gait.py's port (two frozen reference slices)
  seek   seek.py part: food eyes -> steer line
  cord   cord.py relay part, one slice per segment: steer line from the head down the body
  leg    leg.py part per leg (the right legs run its reflection)
Ports: a read-out handed unchanged to another part's input channel on the next tick (clock -> wave head; seek -> cord head; wave slice i and
cord slice i -> both legs of segment i; leg angle and lift -> the leg part). Inside the wave chain the join is gait.py's two-slice port."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'walk'))
import vol as V, leg as LG, seek as SK, cord as CD
import milli as M, crawl as C
from handcheck import teacher as leg_teacher
G = CD.G; Bd = G.Bd
torch.set_num_threads(1)
TAG = os.environ.get('TAG', '_l1n12'); RING = int(os.environ.get('RING', '11'))


def load_gait(name, seed): return G.load(name, seed)


def wave_part(seed): return load_gait(f'gait_invert_ported_s{seed}{TAG}', seed)
def port_part(): return load_gait(f'gait_body_ref{TAG}', 0)
def cord_part(seed): net = V.W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/../ribbon/runs/cord_relay_s{seed}.pt', map_location='cpu')['state']); return Bd.params(net, True)


class Clock:
    """a ring of n slices of one chain part, kicked once at birth through slice 0 for n ticks: for an `invert` part a half sine (one pass
    round the ring turns it over, so the ring holds a sine of period 2n), for a `body` part a full sine (period n)."""
    def __init__(self, p, n=RING, B=1, invert=True): self.R = V.Ribbon([p], [0] * n, loop=True, B=B); self.n = n; self.t = 0; self.inv = invert
    def kick(self, t): return (math.sin(math.pi * t / self.n) if self.inv else math.sin(2 * math.pi * t / self.n)) if t < self.n else 0.0
    def step(self):
        x = torch.zeros(self.R.h.shape[0], self.n, 2); x[:, :, 1] = 1.0; x[:, 0, 0] = self.kick(self.t); self.t += 1
        return self.R.step(x)[:, 0, 0]


class Brain:
    """every part of one bug; step(eyes, legs a, h) -> muscle commands. `hand` replaces chosen parts by their teacher rules (baselines)."""
    def __init__(self, ns, wave, port, cordp, legp, seekp, clockp=None, split=None, hand=(), steer=None):
        self.ns, self.hand, self.steer = ns, set(hand), steer; split = split or max(1, ns // 2)
        self.clock = Clock(clockp if clockp is not None else wave)
        self.owner = [1] * split + [0] * G.PW + [1] * (ns - split); self.seg = [i for i, o in enumerate(self.owner) if o == 1] if True else None
        self.seg = list(range(split)) + list(range(split + G.PW, len(self.owner)))
        self.wave = V.Ribbon([port, wave], self.owner); self.cord = V.Ribbon([cordp], [0] * ns)
        self.legL, self.legR = LG.legs_ribbon(legp, ns); self.seekR = V.Ribbon([seekp], [0] * SK.NSLICE)
        self.c_out = torch.zeros(1); self.s_out = torch.zeros(1); self.t = 0; self.rng = np.random.default_rng(0)

    def step(self, eye, a, h, side, sg):
        t = self.t; self.t += 1
        # seek: eyes -> steer line
        if 'seek' in self.hand: s0 = float(SK.teacher(np.array(eye[0]), np.array(eye[1])))
        else: s0 = float(self.seekR.step(torch.tensor(eye, dtype=torch.float32)[None, None].expand(1, SK.NSLICE, 2))[0, -1, 0])
        if self.steer is not None: s0 = self.steer(t)
        # cord: steer line down the body (input = last tick's seek read-out)
        x = torch.zeros(1, self.ns, 2); x[:, :, 1] = 1.0; x[:, 0, 0] = self.s_out; s_seg = self.cord.step(x)[0, :, 0]; self.s_out = torch.tensor(s0)
        if 'cord' in self.hand: s_seg = torch.full((self.ns,), s0)
        # clock and wave
        c = self.clock.step() if 'clock' not in self.hand else torch.tensor([math.sin(2 * math.pi * t / (2 * RING))])
        x = torch.zeros(1, len(self.owner), 2); x[:, :, 1] = 1.0; x[:, 0, 0] = self.c_out; y_all = self.wave.step(x)[0, :, 0]; self.c_out = c
        y = y_all[self.seg]
        if 'wave' in self.hand: y = torch.tensor(LG.wave(t, self.ns, 2 * RING, 0.0), dtype=torch.float32)
        yl, sl = y.numpy()[sg], s_seg.numpy()[sg]
        if 'leg' in self.hand:
            sw, lf = leg_teacher(yl, a, h, sl, side); return np.stack([sw, lf], 1), s0
        xin = LG.leg_inputs(yl, sl, a, h); xt = torch.tensor(xin, dtype=torch.float32)
        with torch.no_grad():
            ol = self.legL.step(xt[0::2][:, None].expand(-1, LG.NSLICE, -1))[:, -1]; orr = self.legR.step(xt[1::2][:, None].expand(-1, LG.NSLICE, -1))[:, -1]
        act = np.zeros((2 * self.ns, 2)); act[0::2] = ol.numpy(); act[1::2] = orr.numpy(); return act, s0


R_ARENA, NFOOD, EAT, SECS = 20.0, 10, 1.5, float(os.environ.get('SECS', '60'))


def new_food(rng, n): r = R_ARENA * np.sqrt(rng.random(n)); a = rng.uniform(0, 2 * np.pi, n); return np.stack([r * np.cos(a), r * np.sin(a)], 1)


@torch.no_grad()
def day(brain, ns, world_seed, track=False):
    rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = new_food(rng, NFOOD); eaten = 0; path = []; steps = int(SECS / C.DT); leg = None
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = SK.eyes(head, e.th, food)
        act, s0 = brain.step(eye, e.a, e.h, e.side, e.sg)
        *_, info = e.step(act)
        d = np.hypot(*(food - head).T); hit = d < EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = new_food(rng, int(hit.sum()))
        if track and t % 10 == 0: path.append([float(head[0]), float(head[1]), float(e.th), float(s0)])
    out = dict(eaten=eaten, dist=float(np.hypot(info['x'], info['y'])))
    if track: out['path'] = path
    return out


def clock_test():
    out = {}
    for seed in (1, 2, 3):
        p = wave_part(seed)
        for n in (9, 11, 13):
            ck = Clock(p, n); ys = np.array([float(ck.step()[0]) for _ in range(3000)])
            late = ys[2000:]; zc = np.where(np.diff(np.sign(late)) > 0)[0]
            per = float(np.mean(np.diff(zc))) if len(zc) > 2 else None; amp = float(np.max(np.abs(late)))
            early = ys[100:300]; zc2 = np.where(np.diff(np.sign(early)) > 0)[0]; per_e = float(np.mean(np.diff(zc2))) if len(zc2) > 2 else None
            out[f's{seed}_n{n}'] = dict(period_late=per, period_early=per_e, amp_late=amp, amp_early=float(np.max(np.abs(early))))
            print(f'clock: wave part s{seed}, ring of {n}: period early {per_e} late {per}, amplitude early {np.max(np.abs(early)):.2f} late {amp:.2f} (design 2n = {2 * n})', flush=True)
    json.dump(out, open(f'{HERE}/results/clock{TAG}.json', 'w'), indent=1)


def make(seed, ns, hand=(), steer=None, mix=None):
    if seed is None and mix is None: raise ValueError
    m = mix or dict(wave=seed, cord=seed, leg=seed, seek=seed)
    return Brain(ns, wave_part(m['wave']), port_part(), cord_part(m['cord']), LG.load(m['leg']), SK.load(m['seek']), hand=hand, steer=steer)


# bug = seeds of (wave + clock, cord, leg, seek). Wave part seed 1 failed alone (gait thread, round 1), so bug '3111' borrows wave seed 3
# and '1111' shows what a failed part does.
BUGS = os.environ.get('BUGS', '2222,3333,3111,1111').split(',')


def arena(worlds=int(os.environ.get('WORLDS', '30')), nss=(4, 5, 6, 8)):
    nss = tuple(int(x) for x in os.environ['NSS'].split(',')) if 'NSS' in os.environ else nss
    res = []; conds = os.environ.get('CONDS', 'parts,teacher,straight,random').split(',')
    for ns in nss:
        for cond in conds:
            for seed in (BUGS if cond == 'parts' else ('-',)):
                for w in range(worlds):
                    if cond == 'parts': b = make(None, ns, mix=dict(zip(('wave', 'cord', 'leg', 'seek'), map(int, seed))))
                    elif cond == 'teacher': b = make(1, ns, hand=('seek', 'cord', 'clock', 'wave', 'leg'))
                    elif cond == 'straight': b = make(1, ns, hand=('seek', 'cord', 'clock', 'wave', 'leg'), steer=lambda t: 0.0)
                    else:
                        line = CD.line(1, int(SECS / C.DT) + 10, np.random.default_rng(5000 + w))[0].numpy() * 0.6
                        b = make(1, ns, hand=('seek', 'cord', 'clock', 'wave', 'leg'), steer=lambda t, l=line: float(l[t]))
                    r = day(b, ns, 100000 + w); res.append(dict(ns=ns, cond=cond, seed=seed, world=w, **r))
                e = [r['eaten'] for r in res if r['ns'] == ns and r['cond'] == cond and r['seed'] == seed]
                print(f'ns {ns} {cond:8s} seed {seed}: food eaten mean {np.mean(e):.2f} (sd {np.std(e):.2f}, {len(e)} worlds), walked {np.mean([r["dist"] for r in res if r["ns"] == ns and r["cond"] == cond and r["seed"] == seed]):.1f} m', flush=True)
    json.dump(res, open(f'{HERE}/results/arena{TAG}{os.environ.get("OUT", "")}.json', 'w'), indent=1)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'arena'
    if cmd == 'clock': clock_test()
    elif cmd == 'arena': arena()
