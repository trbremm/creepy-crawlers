"""Turning by bending (2026-12-08, owner: "long animals turn like a tank instead of using their flexibility").

The library bug (library/compose.py) has a stiff body: walk/milli.py's bend joints get no command, and the steer goes down the cord
to the legs, which stride harder on one side. On a long body that is a tank turn: the whole body pivots and the tail slides sideways.

Here the steer bends the head joint, and the bend travels down the body as the body walks, so each segment turns where the head
turned (follow the leader). No new training: the travelling bend is the shelf relay chain (`relay` job, density-averaged
`relay_avg_s3` on the shelf) **clocked by distance instead of time**: it takes one tick each time the head frame has walked SEG / M
forward (an odometer from the body's forward speed sense), so a value the head wrote reaches joint k after the body has walked k
segments. Joint k's target is the arrow of the chain slot whose measured lag is k * M relay ticks. A stopped bug keeps its shape
(the chain is not ticked). Hand-written: the odometer, the head gain G (bend = -G * steer * BMAX) and the joint servo
(bend velocity = (target - bend) / (VB * DT), clipped), like the other port conventions.

Arms (ARM):
  tank    the toy's bug as it is (stiff body, legs steer)
  arc     every joint bends to the head's target at once (time, not distance): a coil, the control for the distance clock
  hand    the hand follow-the-leader rule of the critters Millipede (b_k += r (b_{k-1} - b_k), r = forward speed * DT / SEG)
  follow  the relay chain clocked by distance (the new board)
  joint   one relay piece per joint, clocked by distance (PR 62's board)
  xdelay, xleak  controls (2026-12-09): joint's odometer and wiring with an exact delay / an exact leaky follower in place of each piece
  leaky   joint's wiring with the trained FOLLOW cell (library/follow_school.py; FOLLOW=<shelf name>) in place of each relay piece
LEGS=0: legs hear no steer (they walk straight; only the body turns). LEGS=1: legs still steer too.

Tests: (1) turn test: walk straight 4 s, then steer held at +-STEER for 8 s; head path radius, sideways slip of every segment
(share of segment-centre motion across its own axis; a tank turn drags the tail sideways), follow error (how far the tail segment
centre passes from the head's path). (2) the food arena of bug/bug.py (20 m disc, 10 food, 60 s).
  ARM=follow LEGS=0 NS=12 BUGS=A,B,C WORLDS=6 python library/bendsteer.py   -> library/results/bendsteer_<arm>_legs<L>_ns<NS><OUT>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib, compose as CP, port as PT
import importlib.util as _iu
_sp = _iu.spec_from_file_location('libexport', os.path.join(HERE, 'export_libbug.py')); EX = _iu.module_from_spec(_sp); _sp.loader.exec_module(EX)
import bug as BG, milli as M, crawl as C, seek as SK
torch.set_num_threads(1)

ARM, LEGS, NS = os.environ.get('ARM', 'joint'), float(os.environ.get('LEGS', '0')), int(os.environ.get('NS', '12'))
BUGS = os.environ.get('BUGS', 'A,B,C').split(','); WORLDS = int(os.environ.get('WORLDS', '6')); OUT = os.environ.get('OUT', '')
G, MSUB, STEER = float(os.environ.get('G', '1.0')), int(os.environ.get('MSUB', '0')) or None, float(os.environ.get('STEER', '0.5'))
RELAY = os.environ.get('RELAY', 'relay_avg_s2'); PIECE = int(os.environ.get('PIECE', '4')); DENS = float(os.environ.get('DENS', '1'))   # DENS: point density of the relay (port strips are 1x; see note)
FOLLOW = os.environ.get('FOLLOW', 'follow_avg_s1')                     # ARM=leaky: the shelf FOLLOW cell
TURN = int(os.environ.get('TURN', '1')); ARENA = int(os.environ.get('ARENA', '1'))


class FollowCord:
    """the relay chain clocked by distance: one relay tick per SEG / MSUB of forward travel"""
    def __init__(self, nj, relay=RELAY, msub=MSUB):
        msub = msub or PIECE + 1; self.nj, self.msub = nj, msub; need = (nj - 1) * msub + 2
        n = int(math.ceil(need / (PIECE + 1))) * PIECE + PIECE; cuts = [PIECE] * (n // PIECE)
        self.ch = CP.Chain([[relay, c] for c in cuts], lambda nm: lib.load(nm)); self.slot_lag = self._lags(cuts, relay)
        want = np.arange(1, nj) * msub
        self.pick = [int(np.argmin(np.abs(self.slot_lag - w))) for w in want]          # chain slot read by joint k (k = 1 .. nj-1)
        self.lag_err = [float(self.slot_lag[p] - w) for p, w in zip(self.pick, want)]
        self.odo = 0.0; self.out = np.zeros(nj - 1)

    @staticmethod
    @torch.no_grad()
    def _lags(cuts, relay):
        """measured lag of every part slot: ticks until it first passes half of a held step of 0.8 at the head"""
        ch = CP.Chain([[relay, c] for c in cuts], lambda nm: lib.load(nm)); S = len(ch.seg); lag = np.full(S, 1e9); head = torch.tensor([[0.8, 0.0]])
        for t in range(1, 6 * S + 20):
            x = ch.step(head)[0].numpy()
            for i in range(S):
                if lag[i] > 1e8 and x[i] > 0.4: lag[i] = t
        return lag

    @torch.no_grad()
    def step(self, head_val, fwd):
        """head_val: the head joint's target / BMAX; fwd: forward travel this tick (m). Returns targets / BMAX of joints 1 .. nj-1."""
        self.odo += max(0.0, fwd); h = torch.tensor([[float(head_val), 0.0]])
        while self.odo >= M.SEG / self.msub:
            self.odo -= M.SEG / self.msub; x = self.ch.step(h)[0].numpy(); self.out = x[self.pick]
        return self.out


class JointCords:
    """one relay piece per joint (PIECE slices behind a field slice), all clocked by distance. Walking forward, joint k's piece hears
    the bend of joint k-1 (the head joint hears the steer); walking backward, joint k's piece hears joint k+1 (the last joint hears the
    steer): the leading end leads either way, and a change of direction starts from the body's real shape (the pieces hear the bend
    sensors, not each other). Joint k's target is the last slice of its piece; one piece = MSUB relay ticks per segment of travel."""
    def __init__(self, nj, relay=RELAY, follow=None):
        self.nj = nj; self.oi = -1
        if follow:                                                            # ARM=leaky: the trained leaky follower cell (library/follow_school.py)
            mt = lib.meta(follow); p = lib.load(follow); self.slots = [None if c == 'F' else p for c in mt['port']['slots']]; self.oi = mt['port']['out_slices'][0]
            self.st = PT.Strip(self.slots); self.msub = int(round(mt['school']['env']['RATE']))   # one segment of travel = RATE odometer ticks
        else: p = lib.load(relay); self.slots = [None] + [p] * PIECE; self.st = PT.Strip(self.slots); self.msub = self._lag()
        if DENS != 1:                                                         # the piece at another point density (jitter 0.05), averaged links
            import density as DN; self.st = DN.DenseStrip(self.slots, DENS, True, np.random.default_rng(int(DENS * 100) + nj))
        self.h = self.st.zeros(nj); self.out = np.zeros(nj); self.odo = 0.0

    @torch.no_grad()
    def _lag(self):
        st = PT.Strip(self.slots); h = st.zeros(1)
        for t in range(1, 40):
            h, ar = st.step(h, torch.tensor([[[0.8, 0.0]]]))
            if ar[0, -1, 0] > 0.4: return t
        return PIECE + 1

    @torch.no_grad()
    def step(self, lead, b, fwd):
        """lead: the leading joint's target / BMAX; b: bends / BMAX now; fwd: signed travel this tick -> targets / BMAX of all joints"""
        self.odo += fwd; d = M.SEG / self.msub
        while abs(self.odo) >= d:
            sg = 1.0 if self.odo > 0 else -1.0; self.odo -= sg * d
            src = np.concatenate([[lead], b[:-1]]) if sg > 0 else np.concatenate([b[1:], [lead]])
            f = torch.zeros(self.nj, 1, 2); f[:, 0, 0] = torch.tensor(src, dtype=torch.float32)
            self.h, ar = self.st.step(self.h, f); self.out = ar[:, self.oi, 0].numpy().copy()
        return self.out


class ExactCords(JointCords):
    """controls for the follow school (2026-12-09): the same odometer and wiring as JointCords, but each joint's piece replaced by an exact
    rule. EXACT=delay: the leading neighbour's bend MSUB odometer ticks ago (what the relay piece approximates); EXACT=leak: a leaky
    follower, out += (src - out) / MSUB per odometer tick (the hand follow-the-leader rule on the odometer clock)."""
    def __init__(self, nj, mode):
        self.nj, self.mode, self.msub = nj, mode, PIECE + 1; self.out = np.zeros(nj); self.odo = 0.0; self.buf = [np.zeros(nj) for _ in range(self.msub)]

    def step(self, lead, b, fwd):
        self.odo += fwd; d = M.SEG / self.msub
        while abs(self.odo) >= d:
            sg = 1.0 if self.odo > 0 else -1.0; self.odo -= sg * d
            src = np.concatenate([[lead], b[:-1]]) if sg > 0 else np.concatenate([b[1:], [lead]])
            if self.mode == 'delay': self.buf.append(src.copy()); self.out = self.buf.pop(0)
            else: self.out = self.out + (src - self.out) / self.msub
        return self.out


class Bender:
    def __init__(self, arm, nj):
        self.arm, self.nj = arm, nj; self.tgt = np.zeros(nj); self.fc = FollowCord(nj) if arm == 'follow' else None
        self.jc = JointCords(nj) if arm == 'joint' else JointCords(nj, follow=FOLLOW) if arm == 'leaky' else ExactCords(nj, arm[1:]) if arm in ('xdelay', 'xleak') else None
        if arm in ('xdelay', 'xleak', 'leaky'): self.arm = 'joint'

    def act(self, s0, b, vf):
        """steer s0 (> 0 = left), current bends b, forward speed vf -> bend action in [-1, 1]"""
        if self.arm == 'tank': return None
        h = float(np.clip(-G * s0, -1, 1)); self.tgt[0] = h * M.BMAX
        if self.arm == 'arc': self.tgt[1:] = h * M.BMAX
        elif self.arm == 'hand':
            r = min(1.0, abs(vf) * C.DT / M.SEG)
            if vf >= 0: self.tgt[1:] += r * (b[:-1] - self.tgt[1:])
            else: self.tgt[:-1] += r * (b[1:] - self.tgt[:-1]); self.tgt[-1] = -h * M.BMAX
        elif self.arm == 'follow': self.tgt[1:] = self.fc.step(h, vf * C.DT) * M.BMAX
        elif self.arm == 'joint':
            out = self.jc.step(h if vf >= 0 else -h, b / M.BMAX, vf * C.DT) * M.BMAX
            if vf >= 0: self.tgt[1:] = out[1:]
            else: self.tgt[:-1] = out[:-1]; self.tgt[-1] = -h * M.BMAX; self.tgt[0] = out[0]
        return np.clip((self.tgt - b) / (M.VB * C.DT), -1, 1)


def brain(bug, ns, rev=False):
    sp = EX.spec(bug, ns); sp['leg_steer'] = LEGS if ARM != 'tank' else 1.0; sp['reverse'] = bool(rev); return CP.Brain(sp)


class Meter:
    """sideways slip of segment centres and the tail's distance from the head's path"""
    def __init__(self, e, rev=False): self.e = e; self.rev = rev; self.prev = None; self.side = 0.0; self.along = 0.0; self.trail = []; self.ferr = []

    def tick(self, t):
        e = self.e; c, psi = e.shape(); w = e.to_world(c); ang = e.th + psi
        if t % 25: return self._trail(t, w)                                   # windows of 0.5 s: the gait's own wobble averages out
        if self.prev is not None:
            d = w - self.prev; ax = np.stack([np.cos(ang), np.sin(ang)], 1); par = (d * ax).sum(1); perp = d[:, 0] * -ax[:, 1] + d[:, 1] * ax[:, 0]
            self.side += float(np.abs(perp).sum()); self.along += float(np.abs(par).sum())
        self.prev = w; self._trail(t, w)

    def _trail(self, t, w):
        if t % 5 == 0:
            lead, tail = (w[-1], w[0]) if self.rev else (w[0], w[-1]); self.trail.append(lead.copy())
            if len(self.trail) > 20:
                T = np.array(self.trail[:-4]); self.ferr.append(float(np.min(np.hypot(*(T - tail).T))))

    def res(self): return dict(sideways=self.side / max(self.along + self.side, 1e-9), follow_err=float(np.mean(self.ferr)) if self.ferr else None)


@torch.no_grad()
def turn_test(bug, ns, sign, seed=7, rev=False, slalom=False):
    """rev: the bug walks backwards (legs mirrored), the tail leads; the 'head' measured is then the tail end.
    slalom: steer +-STEER switched every 3 s instead of held (where a whole-body arc swings the body and a travelling bend does not)"""
    e = M.Millipede(ns); e.reset(seed); br = brain(bug, ns, rev); bd = Bender(ARM, ns - 1); mt = Meter(e, rev); vf = 0.0; heads = []
    T0, T1 = int(4 / C.DT), int(12 / C.DT)
    for t in range(T0 + T1):
        c, _ = e.shape(); head = e.to_world(c[-1] - np.array([M.SEG / 2, 0]) if rev else c[0] + np.array([M.SEG / 2, 0]))
        s = 0.0 if t < T0 else (sign * STEER * (1 if ((t - T0) // int(3 / C.DT)) % 2 == 0 else -1) if slalom else sign * STEER)
        act, _ = br.step(np.zeros(2), e.a, e.h, e.side, e.sg, steer=s)       # eyes dark; the steer comes from outside
        ba = bd.act(s, e.b, vf); _, _, _, body, info = e.step(act, ba); vf = body[0]
        if t >= T0: mt.tick(t); heads.append(head)
    H = np.array(heads[int(2 / C.DT):]); r = circle_radius(H) if not slalom else None
    return dict(radius=r, heading_change=float(e.th), **mt.res(), dist=float(np.hypot(info['x'], info['y'])))


def circle_radius(P):
    """least-squares circle through points P (Kasa fit); inf if straight"""
    x, y = P[:, 0], P[:, 1]; A = np.stack([x, y, np.ones_like(x)], 1); b = x ** 2 + y ** 2
    sol, *_ = np.linalg.lstsq(A, b, rcond=None); cx, cy = sol[0] / 2, sol[1] / 2; r2 = sol[2] + cx ** 2 + cy ** 2
    return float(math.sqrt(r2)) if r2 > 0 and r2 < 1e6 else float('inf')


def lead_pose(e, rev):
    """the leading end and the way it faces: the head, or walking backwards the tail end (eyes there, facing back)"""
    c, psi = e.shape()
    if not rev: return e.to_world(c[0] + np.array([M.SEG / 2, 0])), e.th
    k = -1; d = np.array([np.cos(psi[k]), np.sin(psi[k])]); return e.to_world(c[k] - M.SEG / 2 * d), e.th + psi[k] + np.pi


@torch.no_grad()
def day(bug, ns, world_seed, rev=False):
    rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    br = brain(bug, ns, rev); bd = Bender(ARM, ns - 1); mt = Meter(e, rev); vf = 0.0
    food = BG.new_food(rng, BG.NFOOD); eaten = 0
    for t in range(int(BG.SECS / C.DT)):
        head, hth = lead_pose(e, rev); eye = SK.eyes(head, hth, food)
        act, s0 = br.step(eye, e.a, e.h, e.side, e.sg)
        _, _, _, body, info = e.step(act, bd.act(s0, e.b, vf)); vf = body[0]; mt.tick(t)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = BG.new_food(rng, int(hit.sum()))
    return dict(eaten=eaten, dist=float(np.hypot(info['x'], info['y'])), **mt.res())


@torch.no_grad()
def reference(bug, ns, steps, rev, world_seed=100000):
    """bug.py's day with turning by bending (ARM, LEGS as set), tick by tick, for walk/web/bend_test.js"""
    rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    br = brain(bug, ns, rev); bd = Bender(ARM, ns - 1); vf = 0.0; food = BG.new_food(rng, BG.NFOOD); eaten = 0
    rec = dict(bug=bug, ns=ns, rev=rev, arm=ARM, legs=LEGS, relay=RELAY, a0=e.a.tolist(), th0=float(e.th), food0=food.tolist(), new=[], ticks=[])
    for t in range(steps):
        head, hth = lead_pose(e, rev); eye = SK.eyes(head, hth, food); a, h, q = e.a.copy(), e.h.copy(), e.b.copy()
        act, s0 = br.step(eye, e.a, e.h, e.side, e.sg); ba = bd.act(s0, e.b, vf); _, _, _, body, info = e.step(act, ba)
        rec['ticks'].append(dict(eye=[float(x) for x in eye], a=a.tolist(), h=h.tolist(), q=q.tolist(), vf=float(vf), act=np.asarray(act, float).tolist(), bact=np.asarray(ba, float).tolist(),
                                 s0=float(s0), pos=e.pos.tolist(), th=float(e.th)))
        vf = body[0]; d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); nf = BG.new_food(rng, int(hit.sum())); food[hit] = nf; rec['new'].append([t, np.where(hit)[0].tolist(), nf.tolist()])
    rec['eaten'] = eaten; path = os.path.join(HERE, 'results', f'js_ref_bend_{bug}_ns{ns}{"_rev" if rev else ""}.json'); json.dump(rec, open(path, 'w'))
    print(f'reference bend {bug} ns {ns} {"backward" if rev else "forward"}: {steps} ticks, ate {eaten}; wrote {path}', flush=True)


def main():
    t0 = time.time(); res = dict(arm=ARM, legs=LEGS, ns=NS, G=G, msub=MSUB, relay=RELAY, dens=DENS, steer=STEER, turn=[], arena=[])
    if ARM == 'follow': fc = FollowCord(NS - 1); res['lag_err'] = fc.lag_err; print(f'follow cord: slots {fc.pick}, lag error {fc.lag_err}', flush=True)
    for b in BUGS:
        if TURN:
            for rev in (False, True):
                for sl in (False, True):
                    for sg in (1, -1):
                        r = turn_test(b, NS, sg, rev=rev, slalom=sl); res['turn'].append(dict(bug=b, sign=sg, rev=rev, slalom=sl, **r))
                        print(f'{ARM} legs{LEGS:g} ns{NS} bug {b} {"backward" if rev else "forward"} {"slalom" if sl else "turn"} {sg:+d}: radius {r["radius"] or 0:.2f} m, heading {r["heading_change"]:+.2f} rad, '
                              f'sideways {r["sideways"]:.3f}, tail off path {r["follow_err"]:.2f} m, dist {r["dist"]:.1f} m  {time.time() - t0:.0f}s', flush=True)
        for rev in ((False, True) if ARENA else ()):
            for w in range(WORLDS):
                r = day(b, NS, 100000 + w, rev); res['arena'].append(dict(bug=b, world=w, rev=rev, **r))
            a = [r for r in res['arena'] if r['bug'] == b and r['rev'] == rev]
            print(f'{ARM} legs{LEGS:g} ns{NS} bug {b} {"backward" if rev else "forward"} arena: food {np.mean([r["eaten"] for r in a]):.2f} sd {np.std([r["eaten"] for r in a]):.2f}, sideways {np.mean([r["sideways"] for r in a]):.3f}, '
                  f'tail off path {np.mean([r["follow_err"] for r in a]):.2f} m ({WORLDS} worlds)  {time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); fn = f'{HERE}/results/bendsteer_{ARM}_legs{LEGS:g}_ns{NS}{"_x%g" % DENS if DENS != 1 else ""}{OUT}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1); print('wrote', fn)


if __name__ == '__main__':
    if '--ref' in sys.argv:
        for b, ns, steps, rev in (('A', 12, 1500, False), ('B', 8, 1500, True), ('C', 16, 1000, False)): reference(b, ns, steps, rev)
    else: main()
