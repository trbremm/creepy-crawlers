"""Mini skills, each trained on the dot creature and then plugged unchanged into the legs (owner: "train more mini skills in that fashion", LOG 2026-12-02).
  SKILL=flee SEED=1 python skills.py
Every skill brain has the SAME senses and the same size, so that skills can later be compared, switched or merged:
  target   2 eyes (45 degrees left / right, brightness (1 + cos) / 2, any distance) + nearness clip(1 - distance / 20 m)
  danger   the same three numbers for a predator
  antennae 5 (70 and 25 degrees left, ahead, 25 and 70 degrees right), 6 m long: 1 - distance to the first obstacle / 6
  smell    2 scent tips, 2.5 m out at 35 degrees left / right: strength of a scent trail there (1 on the trail, fading over about 2 m)
  touch    3 patches on the body (60 degrees left, front, 60 degrees right): 1 when an obstacle presses there, fading over 0.5 s. Nothing at a distance.
  ears     2 (pointing 90 degrees left / right): loudness of a chirping sound source, louder when near and on the ear's side, fading over 0.4 s
  warmth   1 sensor with no direction: warmth at the body (1 at the source, falls off over about 15 m), and whether it is rising or falling
  gravity  2 numbers: how steeply the ground rises ahead (pitch) and to the left (roll), slope / 1.5, clipped to [-1, 1]
A sense is 0 when its thing is not in the world. Brain: 22 inputs -> H (6) tanh -> 2 outputs: the turn command in [-1, 1] and
a claw command in [0, 1] (starts near 0).  6 * 22 + 6 + 2 * 6 + 2 = 152 parameters.
Slopes and claws (crawl.py): the ground pulls the body downhill; claws hold on but slow the walk. The dot copies what the trained
legs do (results/legg_slope_response.json, leg set 3, slopes up to 0.5, straight walking): walking speed and turn rate * (1, 0.68, 0.05)
and downhill slide of (3.4, 1.05, 0.45) m/s per unit slope at claw 0, 0.5, 1. Without claws a slope above about 1.6 cannot be climbed.
The dot body answers the turn command like the trained legs (brain.py); on legs the command goes into the frozen `legg` rule.
Skills (300 steps = 6 s episodes; score in metres unless said):
  seek    a target 40 m away, empty field.            score = metres gained towards it
  avoid   45 obstacles, no target.                    score = distance from the start (capped at 36 m) - 10 m per second touching
  flee    a predator starts 8-14 m away and chases at 4.5 m/s (the dot does 5.7 straight, 2.1 turning hard); 1.5 m = caught, episode ends.
                                                      score = mean distance to the predator (capped at 30 m; 0 after being caught)
  orbit   a target 10-15 m away: circle it at 5-9 m.  score = metres of arc swept inside that band - 0.5 * mean |distance - 7|
  hug     one big round obstacle (radius 6-10 m): walk along its wall, 0.2-3 m off.   score = metres of wall passed - 10 m per second touching
  trail   a wiggly scent trail starting under the creature.   score = metres of trail followed (within 2 m of it, in order)
 Sense fundamentals (owner: "something more tactile, localized hearing or such fundamentals that we can later combine"):
  bump    90 obstacles, NO antennae, only touch.              score = distance from the start (capped at 36 m); being stuck is its own cost
  listen  a source 25-35 m away that chirps 0.15 s in every 0.6 s; ears only.   score = metres gained towards it
  warm    a warm spot 20-30 m away; one warmth sensor only.   score = metres gained towards it
 Topology (owner: "touch and maybe sense of gravity to start adding topology (slopes)", "little claws to hold on to the ground or let go"):
  climb   one steep hill (12-22 m high, steepest slope 1.2-2.2), summit 2-2.8 hill widths away; gravity sense only.   score = metres of height gained
  contour start on the steep flank of such a hill: walk round it keeping level (within 10% of the hill's height).      score = metres of arc swept while level
Fine-tune on legs (REVIEW 19:50): FT=<leg set> INIT=runs/skill_<skill>_<b>.npz GENS=30 trains the brain further with the real legs as the body
(does it learn calmer steering?). Every test also reports dcmd = mean |change of the turn command| per second.
Environmental noise (owner: "add the noisy environment ... I was thinking more of environment noise", LOG 2026-12-04). The senses stay exact;
the WORLD gets busier, and everything reaches the creature through the same sense physics. noise = level L >= 0:
  wind      gusts push the body: a drift of up to 0.3 L m/s that changes direction and size every 2 s
  glints    round(2 L) look-alikes wander at 1 m/s within 25 m: things that catch the target eyes (and the danger eyes) at 0.6 of the
            brightness of the real thing, more when near
  leaves    round(4 L) small leaves (radius 0.3 m) blow past at 1-3 m/s: the antennae feel them, the body walks through them
  chirpers  round(L) other chirpers 15-40 m away, each with its own rhythm (0.45-0.8 s); and wind clicks from random directions
            (probability 0.02 L per step, loudness 0.1-0.4)
  smells    round(3 L) odour patches (1.5 m) scattered over the area, at 0.6 of the trail's strength
  drafts    round(2 L) warm and cool puffs (4 m wide, +-0.15) drifting at 1 m/s
  rough     round(6 L) small bumps (0.6 m high, 1.5 m wide) on the ground near the path: they tilt the gravity sense and the slide
The old sensor-noise version (jitter, flicker, spikes) is kept as `sensor_noise` but not used for training.
NOISECUR=1: every training episode draws its own level from U(0, Lmax), Lmax rising from 0 to NOISEMAX (3) over the first 60% of
generations and then staying there, so the brain meets every level from clean to very noisy throughout. Tests add levels 0, 1, 2, 4 (4 never trained).
Env: SKILL, SEED, GENS (150), POP (64), K (4), H (6), STEPS (300), TAG. Outputs runs/skill_<skill>_<seed><tag>.npz, results/skill_<skill>_<seed><tag>.json.
Tests: dot (100 worlds); senses switched off (all inputs 0); a straight walker; and the brain on three sets of trained legs, and on 12 legs."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, crawl_obst as co
from brain import CMD, YAW, SPD, TAU, push_out
from crawl_target import LegGain, wrap
E = os.environ.get
DT, RB, PEN, NI = crawl.DT, co.RB, 10.0, 22
CLAWC, CLAWF, CLAWK = np.array([0, 0.5, 1.0]), np.array([1.0, 0.68, 0.05]), np.array([3.4, 1.05, 0.45])
EYES, ANT5, ANTL, TIPS, TIPL, VP = np.deg2rad([45.0, -45.0]), np.deg2rad([70.0, 25.0, 0.0, -25.0, -70.0]), 6.0, np.deg2rad([35.0, -35.0]), 2.5, 4.5
SKILLS = ('seek', 'avoid', 'flee', 'orbit', 'hug', 'trail', 'bump', 'listen', 'warm', 'climb', 'contour')
NCUR, NMAX = int(E('NOISECUR', '0')), float(E('NOISEMAX', '3'))
EARD = float(E('EARD', '30'))   # distance over which a chirp fades to half. The first listen runs used 8 (too faint at 25-35 m: 3 of 3 learned to spin on the spot)
PATCH, EARS = np.deg2rad([60.0, 0.0, -60.0]), np.deg2rad([90.0, -90.0])


def look(pos, th, P):
    d = P - pos; dist = float(np.hypot(*d)); return np.concatenate([(1 + np.cos(np.arctan2(d[1], d[0]) - th - EYES)) / 2, [np.clip(1 - dist / 20.0, 0, 1)]])


def antennae(pos, th, obs):
    if not len(obs): return np.zeros(5)
    ang = th + ANT5; u = np.stack([np.cos(ang), np.sin(ang)], 1); w = obs[None, :, :2] - pos[None, None, :]; rr = (obs[:, 2] + 0.8 * RB)[None, :]
    pr = (w * u[:, None, :]).sum(2); disc = rr ** 2 - (w ** 2).sum(2) + pr ** 2; sq = np.sqrt(np.maximum(disc, 0))
    t = np.where((disc >= 0) & (pr + sq > 0), np.maximum(pr - sq, 0), np.inf); return np.clip(1 - t.min(1) / ANTL, 0, 1)


def smell(pos, th, pts):
    tip = pos[None, :] + TIPL * np.stack([np.cos(th + TIPS), np.sin(th + TIPS)], 1)
    d = np.hypot(tip[:, None, 0] - pts[None, :, 0], tip[:, None, 1] - pts[None, :, 1]).min(1); return np.exp(-d ** 2 / 8.0)


def push(pos, obs):
    """Push the body out of an obstacle; also give the direction (world angle) from the body to the obstacle it touches."""
    if not len(obs): return pos, False, 0.0
    v = pos - obs[:, :2]; dist = np.hypot(v[:, 0], v[:, 1]); j = int(np.argmin(dist - obs[:, 2]))
    if dist[j] < obs[j, 2] + RB: return obs[j, :2] + v[j] / max(dist[j], 1e-9) * (obs[j, 2] + RB), True, float(np.arctan2(-v[j, 1], -v[j, 0]))
    return pos, False, 0.0


class Brain:
    def __init__(self, H=6): self.H = H; self.n = H * NI + H + 2 * H + 2

    def init(self, rng): H = self.H; return np.concatenate([rng.standard_normal(H * NI) * 0.5, np.zeros(H), rng.standard_normal(2 * H) * 0.5, [0.0, -2.0]])

    def act(self, theta, x):
        """-> (turn command in [-1, 1], claw command in [0, 1])"""
        H = self.H; i = H * NI; o = np.tanh(theta[i + H:i + 3 * H].reshape(2, H) @ np.tanh(theta[:i].reshape(H, NI) @ x + theta[i:i + H]) + theta[-2:])
        return float(o[0]), float((o[1] + 1) / 2)


def height(hill, pos):
    if hill is None: return 0.0
    return float(hill[2] * np.exp(-((pos - hill[:2]) ** 2).sum() / (2 * hill[3] ** 2)))


def grad(hill, pos):
    if hill is None: return np.zeros(2)
    d = pos - hill[:2]; return -d / hill[3] ** 2 * hill[2] * np.exp(-(d ** 2).sum() / (2 * hill[3] ** 2))


def make_world(skill, rng, th0, cone=np.pi):
    """Things in the world, placed relative to the creature's starting heading th0."""
    w = dict(skill=skill, T=None, X=None, obs=np.zeros((0, 3)), pts=None, swept=0.0, band=0.0, n=0, dsum=0.0, prog=0, caught=False, prev=None, ant=True, S=None, Wm=None, touch=np.zeros(3), ear=np.zeros(2), wslow=None, D0=0.0, phase=float(rng.uniform(0, 0.6)), hill=None, h0=0.0)
    a = th0 + rng.uniform(-cone, cone); u = np.array([np.cos(a), np.sin(a)])
    if skill == 'seek': w['T'] = 40.0 * u
    elif skill == 'avoid': w['obs'] = co.field(rng, np.array([1e6, 1e6]), 45)
    elif skill == 'flee': w['X'] = rng.uniform(8, 14) * u
    elif skill == 'orbit': w['T'] = rng.uniform(10, 15) * u
    elif skill == 'hug': r = rng.uniform(6, 10); w['obs'] = np.array([[*( (r + RB + rng.uniform(4, 8)) * u), r]])
    elif skill == 'bump': w['obs'] = co.field(rng, np.array([1e6, 1e6]), 90); w['ant'] = False
    elif skill == 'listen': w['D0'] = rng.uniform(25, 35); w['S'] = w['D0'] * u
    elif skill == 'warm': w['D0'] = rng.uniform(20, 30); w['Wm'] = w['D0'] * u
    elif skill in ('climb', 'contour'):
        sg = rng.uniform(6, 8); A = rng.uniform(12, 22) if skill == 'climb' else rng.uniform(8, 14); r = sg * (rng.uniform(2, 2.8) if skill == 'climb' else rng.uniform(0.9, 1.4))
        w['hill'] = np.array([*(r * u), A, sg]); w['h0'] = height(w['hill'], np.zeros(2))
    elif skill == 'trail':
        h = th0 + rng.uniform(-1.0, 1.0); k = 0.0; p = np.zeros(2); pts = [p.copy()]
        for i in range(180):
            k = 0.9 * k + rng.normal(0, 0.035); h += k; p = p + 0.5 * np.array([np.cos(h), np.sin(h)]); pts.append(p.copy())
        w['pts'] = np.array(pts)
    return w


def sense(w, pos, th):
    x = np.zeros(NI)
    L = w.get('L', 0)
    if w['T'] is not None: x[0:3] = look(pos, th, w['T']); x[0:2] = env_eyes(x[0:2], pos, th, w['glint']) if L else x[0:2]
    if w['X'] is not None: x[3:6] = look(pos, th, w['X']); x[3:5] = env_eyes(x[3:5], pos, th, w['glint']) if L else x[3:5]
    obs = w['obs']
    if L and len(w['leaf']): obs = np.concatenate([obs, np.concatenate([w['leaf'], np.full((len(w['leaf']), 1), 0.3 - 0.8 * RB)], 1)])
    if len(obs) and w['ant']: x[6:11] = antennae(pos, th, obs)
    if w['pts'] is not None:
        x[11:13] = smell(pos, th, w['pts'])
        if L and len(w['patch']): x[11:13] = np.maximum(x[11:13], 0.6 * smell(pos, th, w['patch']))
    x[13:16] = w['touch']; x[16:18] = w['ear']
    if w['Wm'] is not None:
        v = float(np.exp(-np.hypot(*(w['Wm'] - pos)) / 15.0)) + (sum(a * np.exp(-((pos - q) ** 2).sum() / 32.0) for q, a in zip(w['puff'], w['puff_a'])) if L else 0.0); w['wslow'] = v if w['wslow'] is None else w['wslow'] + (v - w['wslow']) * DT / 1.0
        x[18:20] = v, np.clip(10 * (v - w['wslow']), -1, 1)
    if w['hill'] is not None: g = grad(w['hill'], pos) + (env_grad(w, pos) if L else 0); x[20:22] = np.clip(np.array([g[0] * np.cos(th) + g[1] * np.sin(th), -g[0] * np.sin(th) + g[1] * np.cos(th)]) / 1.5, -1, 1)
    return x


SOUNDC = float(E('SOUNDC', '343'))   # speed of sound in m/s (LOG 2026-12-05 10:15, owner: "There should be doppler"): each chirp is heard as emitted d/c earlier
# (retarded time), so moving toward a source shortens its rhythm at the ear (Doppler). Default air, 343 m/s, as in the browser toy (REVIEW 2026-12-05 11:00;
# default changed 2026-12-05 11:25). SOUNDC=0 = instantaneous sound, as in every run before 2026-12-05 10:15 (use it to reproduce those)
MATEP = float(E('MATEP', '0.6'))   # the mate's chirp period in s (LOG 2026-12-05 05:21: 'a different species' test in rhythm.py); default unchanged
EAR_FILTER = None   # callable(world, raw loudness per ear) -> loudness per ear passed on (rhythm.py)
PITCH = int(E('PITCH', '0'))   # LOG 2026-12-05 11:45 (owner: the pitch shift): 1 = every chirper has a pitch (mate 0, others U(-1, 1) octaves) and the ears also
# report loudness in 12 log-spaced pitch bands (-1.2..+1.2 octaves); Doppler shifts each heard pitch by log2(1 - (rate of change of distance) / SOUNDC).
# Off by default: no effect on anything else (pitches come from their own random stream).
BANDS, BANDW = np.linspace(-1.2, 1.2, 12), 0.15


def _bands(a, hp):   # loudness per ear (2,) at heard pitch hp (octaves) -> (2, 12)
    return np.outer(a, np.exp(-0.5 * ((BANDS - hp) / BANDW) ** 2))


def update(w, pos, hit, th=0.0, cdir=0.0):
    """Advance the world one step and keep the running pieces of the score. Returns True when the episode ends early."""
    s = w['skill']; w['n'] += 1; w['band'] += hit
    pp = w.get('_pp'); w['self_v'] = 0.0 if pp is None else float((pos - pp[0]) @ np.array([np.cos(th), np.sin(th)]) / DT); w['self_w'] = 0.0 if pp is None else float(wrap(th - pp[1]) / DT); w['_pp'] = (np.array(pos, float).copy(), float(th))   # own motion (LOG 2026-12-05 10:45), read by rhythm3.py; no effect on behaviour
    if w.get('L', 0): env_step(w)
    w['touch'] = w['touch'] * (1 - DT / 0.5)
    if hit: w['touch'] = np.maximum(w['touch'], np.maximum(0, np.cos(cdir - th - PATCH)))
    if w['S'] is not None:
        d = w['S'] - pos; te = w['n'] * DT - (np.hypot(*d) / SOUNDC if SOUNDC else 0.0); on = ((te + w['phase']) % MATEP) < 0.15
        a = on / (1 + np.hypot(*d) / EARD) * (0.3 + 0.7 * np.maximum(0, np.cos(np.arctan2(d[1], d[0]) - th - EARS))); a_mate = a.copy()
        if PITCH:   # heard pitch of each source: emitted pitch + Doppler (rate of change of its distance)
            if 'chirp_f' not in w: w['chirp_f'] = np.random.default_rng(int(w['phase'] * 1e6) + 77).uniform(-1, 1, len(w.get('chirp', ())))
            dist = [float(np.hypot(*d))] + [float(np.hypot(*(q - pos))) for q in w.get('chirp', ())] if w.get('L', 0) else [float(np.hypot(*d))]
            prev = w.get('_dprev', dist); w['_dprev'] = dist
            shift = [float(np.log2(max(1 - (x - y) / DT / SOUNDC, 0.2))) if SOUNDC else 0.0 for x, y in zip(dist, prev)]
            bands = _bands(a, shift[0]); w['ear_bands_mate'] = bands.copy(); w['mate_shift'] = shift[0]; srcs = [(shift[0], a.copy())]   # every source as (heard pitch, loudness per ear), mate first (rhythm5.py draws any band grid from these)
        if w.get('L', 0):
            for kq, (q, pp, ph) in enumerate(zip(w['chirp'], w['chirp_p'], w['chirp_ph'])):
                d2 = q - pos; on2 = ((w['n'] * DT - (np.hypot(*d2) / SOUNDC if SOUNDC else 0.0) + ph) % pp) < 0.15; a2 = on2 / (1 + np.hypot(*d2) / EARD) * (0.3 + 0.7 * np.maximum(0, np.cos(np.arctan2(d2[1], d2[0]) - th - EARS))); a = np.maximum(a, a2)
                if PITCH: bands = np.maximum(bands, _bands(a2, w['chirp_f'][kq] + shift[kq + 1])); srcs.append((w['chirp_f'][kq] + shift[kq + 1], a2.copy()))
            if w['erng'].uniform() < 0.02 * w['L']:
                ck = w['erng'].uniform(0.1, 0.4) * (0.3 + 0.7 * np.maximum(0, np.cos(w['erng'].uniform(0, 2 * np.pi) - EARS))); a = np.maximum(a, ck)
                if PITCH: bands = np.maximum(bands, ck[:, None] * np.ones(len(BANDS))); srcs.append((np.nan, ck.copy()))   # wind clicks are broadband (pitch nan)
        if PITCH: w['ear_bands'] = bands; w['ear_srcs'] = srcs
        w['ear_raw'], w['ear_mate'] = a, a_mate
        if EAR_FILTER is not None: a = EAR_FILTER(w, a)   # LOG 2026-12-05 05:04: a lobe between the ears' raw loudness and the fading ear trace (rhythm.py); None = unchanged
        w['ear'] = np.maximum(w['ear'] * (1 - DT / 0.4), a)
    if s == 'flee':
        e = pos - w['X']; d = float(np.hypot(*e)); w['X'] = w['X'] + e / max(d, 1e-9) * VP * DT; d = float(np.hypot(*(pos - w['X'])))
        if d < 1.5: w['caught'] = True; return True
        w['dsum'] += min(d, 30.0)
    elif s in ('orbit', 'hug'):
        C = w['T'] if s == 'orbit' else w['obs'][0, :2]; e = pos - C; d = float(np.hypot(*e)); ang = float(np.arctan2(e[1], e[0]))
        sd = d if s == 'orbit' else d - w['obs'][0, 2] - RB; ok = (5 <= sd <= 9) if s == 'orbit' else (0.2 <= sd <= 3)
        if w['prev'] is not None and ok: w['swept'] += wrap(ang - w['prev'])
        w['prev'] = ang; w['dsum'] += abs(sd - 7)
    elif s == 'contour':
        e = pos - w['hill'][:2]; ang = float(np.arctan2(e[1], e[0])); ok = abs(height(w['hill'], pos) - w['h0']) < 0.1 * w['hill'][2]
        if w['prev'] is not None and ok: w['swept'] += wrap(ang - w['prev']) * float(np.hypot(*e))
        w['prev'] = ang
    elif s == 'trail':
        j = w['prog']; seg = w['pts'][j:j + 12]; near = np.nonzero(np.hypot(seg[:, 0] - pos[0], seg[:, 1] - pos[1]) < 2.0)[0]
        if len(near): w['prog'] = j + int(near.max())
    return False


def score(w, pos, steps):
    s = w['skill']
    if s == 'seek': return 40.0 - float(np.hypot(*(w['T'] - pos)))
    if s == 'avoid': return min(float(np.hypot(*pos)), 36.0) - PEN * w['band'] * DT
    if s == 'flee': return w['dsum'] / steps
    if s == 'orbit': return abs(w['swept']) * 7.0 - 0.5 * w['dsum'] / w['n']
    if s == 'hug': return abs(w['swept']) * w['obs'][0, 2] - PEN * w['band'] * DT
    if s == 'climb': return height(w['hill'], pos) - w['h0']
    if s == 'contour': return abs(w['swept'])
    if s == 'bump': return min(float(np.hypot(*pos)), 36.0)
    if s in ('listen', 'warm'): return w['D0'] - float(np.hypot(*((w['S'] if s == 'listen' else w['Wm']) - pos)))
    return 0.5 * w['prog']


def env_make(w, rng, L, th0):
    """Add the environmental clutter of level L to a world."""
    n = lambda k: int(round(k * L)); ang = lambda m: rng.uniform(0, 2 * np.pi, m); rad = lambda m, a, b: rng.uniform(a, b, m)[:, None]
    a = ang(n(2)); w['glint'] = rad(len(a), 3, 25) * np.stack([np.cos(a), np.sin(a)], 1); w['glint_h'] = ang(len(a))
    a = ang(n(4)); w['leaf'] = rad(len(a), 2, 20) * np.stack([np.cos(a), np.sin(a)], 1); w['leaf_v'] = rad(len(a), 1, 3) * np.stack([np.cos(ang(len(a))), np.sin(ang(len(a)))], 1)
    a = ang(n(1)); w['chirp'] = rad(len(a), 15, 40) * np.stack([np.cos(a), np.sin(a)], 1); w['chirp_p'] = rng.uniform(0.45, 0.8, len(a)); w['chirp_ph'] = rng.uniform(0, 0.8, len(a))
    a = ang(n(3)); w['patch'] = rad(len(a), 2, 30) * np.stack([np.cos(a), np.sin(a)], 1)
    a = ang(n(2)); w['puff'] = rad(len(a), 2, 30) * np.stack([np.cos(a), np.sin(a)], 1); w['puff_a'] = rng.choice([-0.15, 0.15], len(a)); w['puff_h'] = ang(len(a))
    a = ang(n(6)); w['bump'] = rad(len(a), 2, 30) * np.stack([np.cos(a), np.sin(a)], 1)
    w['L'], w['gust'], w['erng'] = L, np.zeros(2), rng


def env_step(w):
    L, r = w['L'], w['erng']
    if w['n'] % 100 == 0: a = r.uniform(0, 2 * np.pi); w['gust'] = r.uniform(0, 0.3 * L) * np.array([np.cos(a), np.sin(a)])
    w['glint_h'] = w['glint_h'] + r.normal(0, 0.1, len(w['glint_h'])); w['glint'] = w['glint'] + DT * np.stack([np.cos(w['glint_h']), np.sin(w['glint_h'])], 1)
    w['leaf'] = w['leaf'] + DT * w['leaf_v']; w['puff_h'] = w['puff_h'] + r.normal(0, 0.1, len(w['puff_h'])); w['puff'] = w['puff'] + DT * np.stack([np.cos(w['puff_h']), np.sin(w['puff_h'])], 1)


def env_eyes(x, pos, th, P):
    """Eye brightness with look-alikes: each eye takes the brighter of the real thing and 0.6 x (nearness-weighted) look-alikes."""
    for q in P:
        d = q - pos; dist = float(np.hypot(*d)); b = np.arctan2(d[1], d[0]) - th; x = np.maximum(x, 0.6 * np.clip(1.5 - dist / 20, 0, 1) * (1 + np.cos(b - EYES)) / 2)
    return x


def env_grad(w, pos):
    g = np.zeros(2)
    for q in w.get('bump', ()): d = pos - q; g += -d / 1.5 ** 2 * 0.6 * np.exp(-(d ** 2).sum() / (2 * 1.5 ** 2))
    return g


def sensor_noise(x, rng, L):
    x = x + rng.normal(0, 0.05 * L, x.shape); x = np.where(rng.uniform(size=x.shape) < 0.02 * L, 0.0, x)
    return np.where(rng.uniform(size=x.shape) < 0.01 * L, rng.uniform(size=x.shape), x)


def run(brain, theta, skill, seed, body='dot', legs=None, n_legs=6, steps=300, senses=True, policy='brain', record=False, smooth=0.0, cone=np.pi, noise=0.0):
    """smooth (s): on legs, the turn command is low-pass filtered with this time constant before it reaches the leg rule (LOG 2026-12-02 19:20)."""
    rng = np.random.default_rng(int(seed) + 13); th0 = 0.0
    if body == 'legs':
        env = crawl.Crawler(n_legs); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env); th0 = float(env.th)
    nrng = np.random.default_rng(int(seed) + 977); w = make_world(skill, rng, th0, cone)
    if noise: env_make(w, np.random.default_rng(int(seed) + 978), noise, th0)
    pos, th, c, tr = np.zeros(2), th0, 0.0, []; dcmd, ulast = 0.0, 0.0
    for t in range(steps):
        x = sense(w, pos, th) if senses else np.zeros(NI)
        u, cl = brain.act(theta, x) if policy == 'brain' else (0.0, 0.0); g = grad(w['hill'], pos) + (env_grad(w, pos) if noise else 0); dcmd += abs(u - ulast); ulast = u
        if body == 'dot':
            c += (u - c) * DT / TAU; ac = abs(c); f = np.interp(cl, CLAWC, CLAWF); th += np.sign(c) * np.interp(ac, CMD, YAW) * f * DT
            pos = pos + (np.interp(ac, CMD, SPD) * f * np.array([np.cos(th), np.sin(th)]) - np.interp(cl, CLAWC, CLAWK) * g) * DT
        else:
            c = c + (u - c) * DT / smooth if smooth else u
            env.pull = -crawl.GRAV * g; env.claw = np.full(env.n, cl); leg, bd, info = env.step(ctrl.act(leg, bd, c)); pos, th = env.pos, env.th
        if noise: pos = pos + w['gust'] * DT
        pos, hit, cdir = push(pos, w['obs'])
        if body == 'legs': env.pos = pos
        end = update(w, pos, hit, th, cdir)
        if record: tr.append((pos.copy(), th, u, hit, x.copy(), cl, None if w['X'] is None else w['X'].copy()) + ((env.feet().copy(), env.grip().copy(), ctrl.phi.copy()) if body == 'legs' else ()))
        if end: break
    out = dict(score=float(score(w, pos, steps)), touch=w['band'] / w['n'], caught=bool(w['caught']), dcmd=dcmd / (w['n'] * DT))
    if record: out.update(trace=tr, world=w, env=env if body == 'legs' else None)
    return out


def test(brain, theta, skill, seeds=range(200_000, 200_100), **kw):
    r = [run(brain, theta, skill, s, **kw) for s in seeds]; sc = np.array([q['score'] for q in r])
    return dict(score=float(sc.mean()), sem=float(sc.std() / np.sqrt(len(sc))), touch=float(np.mean([q['touch'] for q in r])), caught=float(np.mean([q['caught'] for q in r])), dcmd=float(np.mean([q['dcmd'] for q in r])), n=len(r))


def main():
    skill, seed, gens, pop, K, H, steps, tag = E('SKILL', 'seek'), int(E('SEED', '1')), int(E('GENS', '150')), int(E('POP', '64')), int(E('K', '4')), int(E('H', '6')), int(E('STEPS', '300')), E('TAG', '')
    sigma, lr = 0.1, 0.05; brain = Brain(H); rng = np.random.default_rng(seed + 1300 + 17 * SKILLS.index(skill)); theta = brain.init(rng); n = brain.n; name = f'skill_{skill}_{seed}{tag}'
    FT = E('FT', ''); ftkw = dict(body='legs', legs=np.load(f'{HERE}/runs/target_legg_6_{FT}.npz')['theta']) if FT else {}
    if E('INIT', ''): theta = np.load(f"{HERE}/{E('INIT')}")['theta'].copy()
    if FT: name = f"skill_{skill}_{seed}_ftlegs{FT}{tag}"
    if NCUR and not FT: name = f'skill_{skill}_{seed}_noisy{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(soundc=SOUNDC, noise_kind='environment', noisecur=NCUR, noisemax=NMAX, ft=E('FT', ''), init=E('INIT', ''), curr=int(E('CURR', '0')), eard=EARD, skill=skill, seed=seed, gens=gens, pop=pop, K=K, H=H, steps=steps, nparams=n); print(json.dumps(cfg), flush=True)
    CURR = int(E('CURR', '0')); cone_of = lambda gen: np.pi if not CURR else np.deg2rad(min(180.0, 45 + 135 * gen / (0.6 * gens)))   # CURR=1: things first appear within 45 degrees of straight ahead, widening to all round by 60% of training (against the 'spin on the spot' trap)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(brain, theta, skill, seeds=range(100_000, 100_020), steps=steps); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  {skill}: score {s['score']:6.2f}  touching {s['touch']:4.0%}  caught {s['caught']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        lev = np.random.default_rng(gseed + 3).uniform(0, NMAX * min(1.0, gen / (0.6 * gens)), K) if NCUR else np.zeros(K)
        F = np.array([np.mean([run(brain, th, skill, gseed + j, steps=steps, cone=cone_of(gen), noise=lev[j], **ftkw)['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, H=H, skill=skill)
    kw = dict(steps=steps); out = dict(dot=test(brain, theta, skill, **kw), dot_senses_off=test(brain, theta, skill, senses=False, **kw), dot_straight=test(brain, theta, skill, policy='straight', **kw))
    for ls in (1, 2, 3):
        legs = np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta']; out[f'legs{ls}'] = test(brain, theta, skill, seeds=range(200_000, 200_030), body='legs', legs=legs, **kw)
    out['legs3_straight'] = test(brain, theta, skill, seeds=range(200_000, 200_030), body='legs', legs=legs, policy='straight', **kw)
    for L in (0, 1, 2, 4): out[f'dot_noise_{L}'] = test(brain, theta, skill, noise=float(L), **kw)
    out['legs1_noise_2'] = test(brain, theta, skill, seeds=range(200_000, 200_030), body='legs', legs=np.load(f'{HERE}/runs/target_legg_6_1.npz')['theta'], noise=2.0, **kw)
    out['legs3_12legs'] = test(brain, theta, skill, seeds=range(200_000, 200_015), body='legs', legs=legs, n_legs=12, **kw)
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} {q['score']:.1f} (touch {q['touch']:.0%}, caught {q['caught']:.0%}, dcmd {q['dcmd']:.1f})" for k, q in out.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
