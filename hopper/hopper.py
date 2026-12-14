"""The grasshopper (log 2026-12-09 00:16): walks on the library bug's parts, and jumps between islands of a pond, judging the distance by
PEERING (swaying its head sideways and reading the parallax), like a real locust.
Body: walk/milli.py at 3 segments (6 legs). Brain: shelf parts only, except the new RANGE cell (hopper/range_school.py):
  walk    library bug spec at 3 segments (clock ring, wave chain, cord relay, seek cell, leg cells through a twist join)   [library/compose.py]
  peer    shelf bearing eye (N 24) -> relay chain as a delay line -> arrow adder (half-turn seam) -> sway-locked seam -> RANGE  [hopper/peer.py]
  charge  arrow adder: 0.4 (range code) - 0.4 (spring code) -> extensor drive; the trigger fires when it reaches 0
Hand-written (physics and a sequencer, a probe for a later "decide" school): shore stop (water 1 m ahead of the head), turn in place
toward the eye's arrow, the sway motor (sine, +-0.6 m, 1.44 s), the catapult (stored range grows with the extensor drive; take-off at 45 deg,
v^2 = g x stored range), ballistic flight, landing or splash.
SWAY=ring RANGE=range_avg_ring_s{k}: sway motor and seam from one relay ring, range part schooled on it (log 2026-12-13 22:24).
Arms (ARMS): parts (range part seed k on eye seed k), hand (true distance, exact charge), nopeer (always a 6 m jump), walk (never jumps).
  python hopper/hopper.py eval      -> hopper/results/pond_eval<TAG>.json
  python hopper/hopper.py record    -> docs/hopper/worlds.js (worlds for the toy)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'walk'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import peer as P
import density as DN, lib, compose as CP
import milli as M, crawl as C, seek as SKE
DT, G = C.DT, 9.81
NS, ISL_R, EAT, SECS, LEAF_T, SPLASH_T = 3, 2.0, 1.5, float(os.environ.get('SECS', '90')), 20.0, 5.0
PEER_T = 60                                         # brain ticks of peering (2.5 sways); PEERSTOP=line: a relay line times it (hopper/peer.py PeerTimer)
PEER_CAP = 200                                      # PEERSTOP=line: named scaffold, the longest peer (as the face phase's 200)
RATE, TRIG, KCH = 10.0, 0.02, 0.4                   # catapult: stored range grows up to RATE m/s; trigger at diff <= TRIG; wiring gain into the adder
RANGE = os.environ.get('RANGE', 'range_avg_v3_s{k}')
EXACT_CHARGE = int(os.environ.get('EXACT_CHARGE', '0'))   # 1: the charge comparison exact (splits the loss between range and charge)
SPEC = dict(segments=NS, clock=dict(part='wave_invert_s2', n=7), wave=[['wave_invert_s3', NS]], seek='seek_v3_s3', antenna=None, twist='angle_s3',
            cord=[['relay_s1', NS]], legs=['leg_s3', 'leg_s3', 'leg_s2', 'leg_s2', 'leg_s3', 'leg_s2'])


# ------------------------------------------------------------------ pond
class Pond:
    """islands (discs of ground, radius ISL_R) on a jittered 3 x 3 grid, centre spacing 7.5 m +- 2 m, no two closer than 5 m (edges >= 1 m apart)"""
    def __init__(self, rng):
        g = np.array([(i, j) for i in range(3) for j in range(3)], float) * 7.5
        while True:
            self.c = g + rng.uniform(-2.0, 2.0, g.shape); dd = np.hypot(*(self.c[:, None] - self.c[None]).transpose(2, 0, 1)) + 99 * np.eye(len(g))
            if dd.min() >= 5.0: break
        self.r = ISL_R
    def island(self, p):
        d = np.hypot(*(self.c - np.asarray(p)[:2]).T); k = int(np.argmin(d)); return k if d[k] < self.r else -1
    def leaf(self, rng, k_now, head):
        """a leaf on a neighbouring island (centre distance <= 9 m), 20% on the current one (at least 2.5 m from the head);
        within 0.8 m of the island's centre"""
        for _ in range(100):
            if k_now >= 0 and rng.random() < 0.2: k = k_now
            else:
                d = np.hypot(*(self.c - self.c[max(k_now, 0)]).T); nb = [i for i in range(len(d)) if 0 < d[i] <= 9.0] or [i for i in range(len(d)) if d[i] > 0]; k = int(rng.choice(nb))
            a, r = rng.uniform(0, 2 * np.pi), 0.8 * np.sqrt(rng.random()); p = self.c[k] + r * np.array([np.cos(a), np.sin(a)])
            if np.hypot(*(p - head)) > 2.5: return p, k
        return p, k


# ------------------------------------------------------------------ peering and charging brains
class PartsPeer:
    """eye -> delay -> adder -> seam -> range cell, and the charge adder; all at density m"""
    def __init__(self, k, m=1.0, rng=None):
        nm = RANGE.format(k=k); ke = int(lib.meta(nm).get('eye', f'chi_mirpair_s{k}')[-1])                # the eye seed the range part was schooled on
        self.k, self.m, self.rng = k, m, rng or np.random.default_rng(k); self.eye = P.EyeB(ke, 1, m, self.rng)
        self.outs = []; self.rp = lib.load(nm); self.ch = DN.DenseStrip([None, lib.load(P.DIFF_PART), None], m, True, self.rng); self.hc = self.ch.zeros(1); self.diff = 1.0
    def eye_step(self, b): self.arrow = self.eye.step(np.asarray(b)[None])[0].numpy(); return self.arrow
    def ring(self):
        """SWAY=ring: the sway motor and seam for one peer from a newborn relay ring (hopper/peer.py RingSway)"""
        if P.SWAY != 'ring': return
        TT = (PEER_CAP if P.PEERSTOP == 'line' else PEER_T) + 1
        u, sg = P.RingSway(1, self.m, self.rng).trace(TT); self.lat = P.ring_lat(u, TT * P.SUBP)[:, 0]; self.seams = sg[:, 0]
    def start_peer(self):
        self.timer = P.PeerTimer(self.m, self.rng) if P.PEERSTOP == 'line' else None
        self.ring(); self.up = P.Upstream(1, self.m, self.rng); self.rs = DN.DenseStrip([None, self.rp, self.rp], self.m, True, self.rng); self.hr = self.rs.zeros(1); self.tb = 0; self.outs = []
    @torch.no_grad()
    def peer_tick(self):
        D = (P.seam_sign(self.tb) if P.SWAY == 'sine' else float(self.seams[self.tb])) * self.up.step(torch.tensor([self.arrow[1]], dtype=torch.float32)); self.tb += 1
        self.hr, ar = self.rs.step(self.hr, torch.stack([D, torch.zeros_like(D)], 1)[:, None]); c = float(ar[0, 1, 0]); self.outs.append(c); return c, float(D[0])
    def range_est(self): return float(P.uncode(np.mean(self.outs[-6:])))
    @torch.no_grad()
    def charge_tick(self, d_target, stored):
        if EXACT_CHARGE: o = self.diff; self.diff = float(P.code(d_target) - P.code(stored)); return o
        f = torch.tensor([[[KCH * P.code(d_target), 0.0], [-KCH * P.code(stored), 0.0]]], dtype=torch.float32)
        self.hc, ar = self.ch.step(self.hc, f); self.diff = float(ar[0, 1, 0]) / KCH; return self.diff


class HandPeer(PartsPeer):
    """true distance, exact charge comparison (the bar for the parts)"""
    def __init__(self, k=0, m=1.0, rng=None): self.true_d = 0.0; self.outs = []; self.diff = 1.0; self.m = m; self.rng = rng or np.random.default_rng(k)
    def eye_step(self, b): self.arrow = np.array([1.0, 0.0]); return self.arrow
    def start_peer(self): self.timer = P.PeerTimer(self.m, self.rng) if P.PEERSTOP == 'line' else None; self.ring(); self.outs = []
    def peer_tick(self): self.outs.append(float(P.code(self.true_d))); return self.outs[-1], 0.0
    def charge_tick(self, d_target, stored): o = self.diff; self.diff = float(P.code(d_target) - P.code(stored)); return o


# ------------------------------------------------------------------ one world
@torch.no_grad()
def world(arm, k, seed, m=1.0, record=False):
    rng = np.random.default_rng(seed); pond = Pond(rng); e = M.Millipede(NS); e.reset(seed)
    k0 = int(rng.integers(len(pond.c))); e.pos = pond.c[k0] + rng.uniform(-0.5, 0.5, 2); e.th = rng.uniform(-np.pi, np.pi)
    brain = CP.Brain(SPEC); pr = HandPeer() if arm in ('hand', 'nopeer', 'walk') else PartsPeer(k, m, np.random.default_rng(1000 + seed))
    eye_p = PartsPeer(k, m, np.random.default_rng(2000 + seed)) if arm in ('hand', 'nopeer', 'walk') else pr       # the face turn always uses a real eye
    leaf, kl = pond.leaf(rng, pond.island(e.pos), e.pos); k_from = pond.island(e.pos); t_leaf = 0.0
    S = dict(mode='walk', t=0, stored=0.0, d_est=0.0, jump=None); out = dict(eaten=0, jumps=0, splashes=0, land_err=[], range_err=[], same_isl=0); ev = []
    frames = []; steps = int(SECS / DT); wait = 0
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); mode = S['mode']
        # the peering eye runs every physics step (head swayed while peering)
        sway = (P.sway(S['t']) if P.SWAY == 'sine' else pr.lat[min(S['t'], len(pr.lat) - 1)]) if mode == 'peer' else 0.0   # SWAY=ring: the ring's sway
        eyep = head + sway * np.array([-np.sin(e.th), np.cos(e.th)]); dv = leaf - eyep
        az = math.atan2(dv[1], dv[0]) - e.th; arrow = eye_p.eye_step(P.blob(az, np.hypot(*dv)))
        if eye_p is not pr: pr.eye_step(None)
        info = dict()
        if wait > 0: wait -= 1
        elif mode == 'walk':
            act, s0 = brain.step(SKE.eyes(head, e.th, leaf[None]), e.a, e.h, e.side, e.sg); e.step(act)
            ahead = head + 1.0 * np.array([np.cos(e.th), np.sin(e.th)])
            if pond.island(ahead) < 0 and pond.island(head) >= 0 and kl != pond.island(head):
                S.update(mode='face' if arm != 'walk' else 'stand', t=0)
            elif any(pond.island(e.to_world(ci)) < 0 for ci in c[:2]):                      # walked off the shore (head or middle segment in the water)
                out['splashes'] += 1; ev.append(('walk_splash', round(t * DT, 2))); wait = int(SPLASH_T / DT); k_back = int(np.argmin(np.hypot(*(pond.c - head).T)))
                e.pos = pond.c[k_back] + 0.6 * (head - pond.c[k_back]) / (np.hypot(*(head - pond.c[k_back])) + 1e-9); e.th += np.pi
        elif mode == 'stand':                                                                   # the walker waits at the shore for a leaf on its island
            if kl == pond.island(head): S.update(mode='walk')
        elif mode == 'face':
            ang = math.atan2(arrow[1], arrow[0]); e.th += float(np.clip(3.0 * ang, -2.0, 2.0)) * DT; S['t'] += 1
            if P.FACESTOP == 'parts':                                                            # FACESTOP=parts: window + hold from shelf parts
                if S['t'] == 1: S['fg'] = P.FaceGate(m, np.random.default_rng(3000 + seed + S.get('nface', 0))); S['nface'] = S.get('nface', 0) + 1
                S['ok'] = 10 if S['fg'].step(ang) else 0
            else: S['ok'] = S.get('ok', 0) + 1 if abs(ang) < 0.06 else 0
            if S['ok'] >= int(os.environ.get('FACEHOLD', 10)) or S['t'] > 200:
                out.setdefault('face_ang', []).append(round(abs(ang), 4)); out.setdefault('face_t', []).append(S['t'])
                S.update(ok=0, t=0); pr.true_d = float(np.hypot(*(leaf - head)))
                if arm == 'nopeer': S.update(mode='charge', d_est=6.0, stored=0.0); pr.diff = 1.0
                else: S.update(mode='peer'); pr.start_peer()
        elif mode == 'peer':
            S['t'] += 1
            if S['t'] % P.SUBP == 0:
                info['c'], info['D'] = pr.peer_tick(); S['done'] = pr.timer.step() if pr.timer is not None else False
            stop = (S.get('done', False) or S['t'] >= PEER_CAP * P.SUBP) if pr.timer is not None else S['t'] >= PEER_T * P.SUBP   # PEERSTOP=line: the relay line ends the peer
            if stop:
                S['done'] = False; out.setdefault('peer_ticks', []).append(S['t'] // P.SUBP)
                S.update(mode='charge', d_est=pr.range_est(), stored=0.0, t=0); pr.diff = 1.0; out['range_err'].append(S['d_est'] - pr.true_d)
        elif mode == 'charge':
            S['t'] += 1
            if S['t'] % P.SUBP == 0:
                diff = pr.charge_tick(S['d_est'], S['stored'])
                if (diff <= TRIG and S['t'] > 3 * P.SUBP) or S['t'] > 150: S.update(mode='air', t=0)
                else: S['stored'] += RATE * float(np.clip(2 * diff, 0, 1)) * DT * P.SUBP
            if S['mode'] == 'air':
                r = max(S['stored'], 0.3) * (1 + 0.03 * rng.standard_normal()); a = e.th + np.deg2rad(2.0) * rng.standard_normal()
                v = math.sqrt(G * r); S['jump'] = dict(p0=e.pos.copy(), dir=np.array([math.cos(a), math.sin(a)]), v=v, T=math.sqrt(2) * v / G, r=r, head0=head.copy()); out['jumps'] += 1; ev.append(('jump', round(t * DT, 2), round(r, 2), round(pr.true_d, 2), round(S['d_est'], 2)))
        elif mode == 'air':
            J = S['jump']; S['t'] += 1; tt = S['t'] * DT; f = min(tt / J['T'], 1.0); e.pos = J['p0'] + f * J['r'] * J['dir']
            info['z'] = J['v'] / math.sqrt(2) * min(tt, J['T']) - 0.5 * G * min(tt, J['T']) ** 2
            if tt >= J['T']:
                c2, _ = e.shape(); head2 = e.to_world(c2[0] + np.array([M.SEG / 2, 0])); out['land_err'].append(float(np.hypot(*(head2 - leaf))))
                if any(pond.island(e.to_world(ci)) < 0 for ci in c2[:2]):                                # head or middle segment in the water
                    out['splashes'] += 1; ev.append(('jump_splash', round(t * DT, 2), round(J['r'], 2), round(pr.true_d, 2))); wait = int(SPLASH_T / DT); e.pos = J['p0']; e.th += 0.0
                e.a[:] = 0; e.h[:] = 0; S.update(mode='walk', t=0, stored=0.0)
        if mode in ('walk', 'air') or wait:
            pass
        d = np.hypot(*(leaf - head)); t_leaf += DT
        if d < EAT and S['mode'] in ('walk', 'stand'):
            ev.append(('eat', round(t * DT, 2))); out['eaten'] += 1; out['same_isl'] += int(kl == k_from); k_from = pond.island(head); leaf, kl = pond.leaf(rng, k_from, head); t_leaf = 0.0
        elif t_leaf > LEAF_T and S['mode'] in ('walk', 'stand'):
            k_from = pond.island(head); leaf, kl = pond.leaf(rng, k_from, head); t_leaf = 0.0
        if record and t % 2 == 0:
            frames.append([round(float(v), 3) for v in (e.pos[0], e.pos[1], e.th, info.get('z', 0.0), sway, S['stored'], S['d_est'], leaf[0], leaf[1])] + [S['mode'][0], int(wait > 0), out['eaten']]
                          + [np.round(e.a, 2).tolist(), np.round(e.h, 2).tolist(), round(float(np.mean(pr.outs[-1:])) if pr.outs else 0.0, 3)])
    res = dict(eaten=out['eaten'], jumps=out['jumps'], splashes=out['splashes'], same_isl=out['same_isl'],
               land_err_med=round(float(np.median(out['land_err'])), 3) if out['land_err'] else None,
               range_abs_med=round(float(np.median(np.abs(out['range_err']))), 3) if out['range_err'] else None,
               range_err=[round(x, 3) for x in out['range_err']], peer_ticks=out.get('peer_ticks', []), face_ang=out.get('face_ang', []), face_t=out.get('face_t', []), events=ev)
    if record: res.update(frames=frames, islands=pond.c.round(3).tolist())
    return res


def evaluate():
    ARMS = os.environ.get('ARMS', 'hand,nopeer,walk,parts').split(','); KS = [int(s) for s in os.environ.get('KS', '1,3').split(',')]
    MS = [float(v) for v in os.environ.get('MS', '1').split(',')]; NW = int(os.environ.get('WORLDS', '10')); rows = []; t0 = time.time()
    for arm in ARMS:
        for k in (KS if arm == 'parts' else [KS[0]]):
            for m in (MS if arm == 'parts' else [1.0]):
                for w in range(NW):
                    r = world(arm, k, 700 + w, m); rows.append(dict(arm=arm, k=k, m=m, world=w, **r)); print(json.dumps({a: b for a, b in rows[-1].items() if a != 'range_err'}), f'{time.time() - t0:.0f}s', flush=True)
    fn = f'{HERE}/results/pond_eval{os.environ.get("TAG", "")}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(dict(secs=SECS, range=RANGE, sway=P.SWAY, rows=rows), open(fn, 'w'), indent=1); print('wrote', fn)


def record():
    """worlds for the toy (docs/hopper/): the same worlds replayed by each arm; frames every 2 physics steps (25 per second)"""
    global RANGE
    arms = [('parts', int(os.environ.get('K', '1'))), ('ring', int(os.environ.get('K', '1'))), ('hand', 0), ('nopeer', 0)]; NW = int(os.environ.get('WORLDS', '3')); out = []
    for w in range(NW):
        for arm, k in arms:
            sw, rg = P.SWAY, RANGE
            if arm == 'ring': P.SWAY, RANGE = 'ring', 'range_avg_ring_s{k}'      # sway and seam from one relay ring (log 2026-12-13 22:24)
            r = world('parts' if arm == 'ring' else arm, k or 1, 700 + w, 1.0, record=True); r.pop('range_err', None); P.SWAY, RANGE = sw, rg
            out.append(dict(arm=arm, k=k, world=w, **r)); print(arm, k, w, {a: b for a, b in r.items() if a not in ('frames', 'islands', 'events')}, flush=True)
    os.makedirs(f'{ROOT}/docs/hopper', exist_ok=True)
    with open(f'{ROOT}/docs/hopper/worlds.js', 'w') as f:
        f.write('// recorded by python hopper/hopper.py record (log 2026-12-09): frame = [x, y, heading, z, sway, stored, range estimate, leaf x, leaf y, mode, splashed, eaten, legs swing[6], legs lift[6], range part output]\n')
        f.write('const HOP = ' + json.dumps(dict(isl_r=ISL_R, eat=EAT, seg=M.SEG, width=M.WIDTH, leg=C.LEG, dt=2 * DT, range=RANGE, worlds=out), separators=(',', ':')) + ';\n')
    print('wrote docs/hopper/worlds.js')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'eval': evaluate()
    elif len(sys.argv) > 1 and sys.argv[1] == 'record': record()
