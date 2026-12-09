"""The meadow: a small world where a choice matters (log 2026-12-09, decision volume design).
A dot bug (heading, speed) on a disc of radius R with NFOOD food items and one spider. Run W worlds at once (numpy).

Body states the bug has to manage (the drives' sources; read by hand as SCAFFOLDS until drive parts exist):
  energy   E: -1/STARVE per s, +EAT_E per food (cap 1). E <= 0: starved (dead).  hunger = 1 - E
  fatigue  F: + TIRE * (speed / VMAX)^2 per s, - REST_F per s when nearly still. F >= 1: exhausted (speed cap EXH_V) until F < EXH_OFF.
Spider: wanders; within CHASE_D it chases at SPIDER_V (slower than the bug's top speed, faster than an exhausted bug) for at most
CHASE_T s, then wanders TIRED_T s. Within CATCH of the bug: caught (dead).
Eyes: two rings of N columns (food, spider), brightness 0.05 + 0.6 c exp(-dphi^2 / 2(acc^2 + size^2)), c = closeness clip(1 - d / SEE).
One brain tick = DT s. A brain gets obs and returns (arrow in the body frame [W, 2], speed command [W] in 0-1).
The body glue (hand): turn rate = TURN_K * angle(arrow), clipped; speed = VMAX * command (capped when exhausted)."""
import os
import numpy as np
HILLS = int(os.environ.get('HILLS', '0')); EFFORT = os.environ.get('EFFORT', 'none')   # hilly meadow + effort body layer (decide/effort_body.py)
R, NFOOD, DT, SECS = 8.0, 5, 0.1, 120.0
VMAX, TURN_K, TURN_MAX = 1.0, 3.0, 3.0
STARVE, EAT_E, EAT_D = 50.0, 0.35, 0.45
TIRE, REST_F, STILL, EXH_V, EXH_OFF = 1.0 / 45, 1.0 / 12, 0.15, 0.3, 0.4
SPIDER_V, WANDER_V, CHASE_D, CHASE_T, TIRED_T, CATCH = 0.8, 0.3, 4.0, 6.0, 5.0, 0.4
N, SEE, SIZE = 24, 6.0, 0.25


def disc(rng, n, r=R * 0.9):
    a = rng.uniform(0, 2 * np.pi, n); d = r * np.sqrt(rng.uniform(0, 1, n)); return np.stack([d * np.cos(a), d * np.sin(a)], -1)


def ring(rel_ang, dist):
    """brightness [W, N] from objects at bearings rel_ang [W, K] (rad, + = left) and distances dist [W, K] (max over objects)"""
    ph = 2 * np.pi * np.arange(N) / N; acc = 0.5 * 2 * np.pi / N
    c = np.clip(1 - dist / SEE, 0, None)[..., None]; size = np.arctan(SIZE / np.maximum(dist, 0.05))[..., None]
    dd = np.remainder(ph - rel_ang[..., None] + np.pi, 2 * np.pi) - np.pi
    return 0.05 + 0.6 * (c * np.exp(-dd ** 2 / (2 * (acc ** 2 + size ** 2)))).max(1)


class Meadow:
    def __init__(self, seeds, spider=True):
        self.W = W = len(seeds); self.rngs = [np.random.default_rng(int(s)) for s in seeds]; self.spider_on = spider
        self.p = np.zeros((W, 2)); self.th = np.zeros(W); self.food = np.zeros((W, NFOOD, 2)); self.sp = np.zeros((W, 2)); self.sth = np.zeros(W)
        for i, g in enumerate(self.rngs):
            self.p[i] = disc(g, 1, R * 0.3)[0]; self.th[i] = g.uniform(0, 2 * np.pi); self.food[i] = disc(g, NFOOD)
            while True:
                self.sp[i] = disc(g, 1)[0]
                if np.hypot(*(self.sp[i] - self.p[i])) > CHASE_D + 1.5: break
            self.sth[i] = g.uniform(0, 2 * np.pi)
        self.E = np.full(W, 0.7); self.F = np.full(W, 0.2); self.exh = np.zeros(W, bool); self.alive = np.ones(W, bool); self.t = 0.0
        self.eaten = np.zeros(W, int); self.caught = np.zeros(W, bool); self.starved = np.zeros(W, bool); self.exh_time = np.zeros(W); self.life = np.zeros(W)
        self.chase = np.zeros(W); self.tired = np.zeros(W); self.v = np.zeros(W); self.ate = np.zeros(W)
        import effort_body as EB; self.EB = EB
        self.H = np.stack([EB.hills(np.random.default_rng(int(s) + 77_777), R) for s in seeds]) if HILLS else None
        self.eff = EB.Effort(W, EFFORT, float(os.environ.get('EM', '1')), int(os.environ.get('ESEED', '1')), np.random.default_rng(int(seeds[0]) + 5)) if HILLS else None
        self.grade = np.zeros(W); self.drive = np.zeros(W); self.D = np.ones(W); self.cmdv = np.zeros(W)

    def obs(self):
        dv = self.food - self.p[:, None]; d = np.hypot(dv[..., 0], dv[..., 1]); a = np.arctan2(dv[..., 1], dv[..., 0]) - self.th[:, None]
        sv = self.sp - self.p; sd = np.hypot(sv[:, 0], sv[:, 1]); sa = np.arctan2(sv[:, 1], sv[:, 0]) - self.th
        food_eye = ring(a, d); spider_eye = ring(sa[:, None], sd[:, None] if self.spider_on else np.full((self.W, 1), 99.0))
        return dict(food_eye=food_eye, spider_eye=spider_eye, hunger=1 - self.E, fatigue=np.clip(self.F, 0, 1), exhausted=self.exh.copy(),
                    speed=self.v / VMAX, drive=self.drive / VMAX, grade=self.grade.copy(), effort=self.D - 1, alive=self.alive.copy(), spider_d=sd, food_d=d.min(1), ate=self.ate.copy())

    def step(self, arrow, speed):
        W, al = self.W, self.alive
        ang = np.arctan2(arrow[:, 1], arrow[:, 0]); om = np.clip(TURN_K * ang, -TURN_MAX, TURN_MAX)
        v = VMAX * np.clip(speed, 0, 1); v = np.where(self.exh, np.minimum(v, EXH_V), v); v = np.where(al, v, 0.0)
        self.th = self.th + np.where(al, om, 0) * DT; drv = v
        if self.H is not None:                                          # hills: the effort layer scales the drive; the grade slows or speeds the ground
            hd = np.stack([np.cos(self.th), np.sin(self.th)], 1); self.grade = (self.EB.grad(self.H, self.p) * hd).sum(1)
            E = self.eff.step(np.clip(self.EB.CS * self.grade + self.EB.CE * (v - self.v) / VMAX, -.5, .5))
            self.D = np.clip(1 + self.EB.KD * E, 0.4, 1.8); drv = v * self.D; drv = np.where(self.exh, np.minimum(drv, EXH_V), drv)
            v = np.clip(drv * (1 - self.EB.KG * self.grade), 0, 1.6 * VMAX)
        self.v = v; self.drive = drv
        self.p = self.p + (v * DT)[:, None] * np.stack([np.cos(self.th), np.sin(self.th)], 1)
        r = np.hypot(*self.p.T); out = r > R
        if out.any():                                                   # the rim: put back on the disc, turn inward
            self.p[out] *= (R / r[out])[:, None]; self.th[out] = np.arctan2(-self.p[out, 1], -self.p[out, 0]) + np.array([g.uniform(-1, 1) for g, o in zip(self.rngs, out) if o])
        # body
        self.E = self.E - np.where(al, DT / STARVE, 0); self.F = self.F + np.where(al, DT * TIRE * (drv / VMAX) ** 2, 0)   # paid for the drive (= the speed on a flat meadow)
        self.F = self.F - np.where(al & (v < STILL * VMAX), DT * REST_F, 0); self.F = np.clip(self.F, 0, 1.0)
        self.exh = np.where(self.F >= 1.0, True, np.where(self.F < EXH_OFF, False, self.exh)); self.exh_time += np.where(al & self.exh, DT, 0)
        # food
        d = np.hypot(*(self.food - self.p[:, None]).transpose(2, 0, 1)); hit = (d < EAT_D) & al[:, None]; self.ate = np.zeros(W)
        for i, j in zip(*np.nonzero(hit)):
            self.eaten[i] += 1; self.ate[i] += 1; self.E[i] = min(1.0, self.E[i] + EAT_E); self.food[i, j] = disc(self.rngs[i], 1)[0]
        # spider
        if self.spider_on:
            sv = self.p - self.sp; sd = np.hypot(*sv.T)
            chasing = al & (sd < CHASE_D) & (self.tired <= 0) & (self.chase < CHASE_T)
            self.chase = np.where(chasing, self.chase + DT, np.where(sd > CHASE_D + 1, 0, self.chase))
            give = self.chase >= CHASE_T; self.tired = np.where(give & (self.tired <= 0), TIRED_T, self.tired - DT); self.chase = np.where(self.tired > 0, 0, self.chase)
            wob = np.array([g.normal(0, 0.6) for g in self.rngs]) * np.sqrt(DT)
            self.sth = np.where(chasing, np.arctan2(sv[:, 1], sv[:, 0]), self.sth + wob)
            sp_v = np.where(chasing, SPIDER_V, WANDER_V); self.sp = self.sp + (sp_v * DT)[:, None] * np.stack([np.cos(self.sth), np.sin(self.sth)], 1)
            rs = np.hypot(*self.sp.T); o = rs > R
            if o.any(): self.sp[o] *= (R / rs[o])[:, None]; self.sth[o] = np.arctan2(-self.sp[o, 1], -self.sp[o, 0])
            c = al & (np.hypot(*(self.p - self.sp).T) < CATCH); self.caught |= c; self.alive &= ~c
        s = self.alive & (self.E <= 0); self.starved |= s; self.alive &= ~s
        self.t += DT; self.life += np.where(self.alive, DT, 0)

    def score(self):
        dead = self.caught | self.starved
        return dict(eaten=self.eaten.astype(float), caught=self.caught.astype(float), starved=self.starved.astype(float), life=self.life.copy(),
                    exhausted_s=self.exh_time.copy(), points=self.eaten - 5.0 * dead)


def run(brain, seeds, secs=SECS, spider=True, trace=False):
    m = Meadow(seeds, spider); brain.reset(m.W); tr = []
    for k in range(int(round(secs / DT))):
        o = m.obs(); a, s = brain.step(o); m.step(a, s)
        if trace: tr.append(dict(p=m.p.copy(), th=m.th.copy(), sp=m.sp.copy(), food=m.food.copy(), E=m.E.copy(), F=m.F.copy(), alive=m.alive.copy(), **getattr(brain, 'last', {})))
        if not m.alive.any(): break
    return (m.score(), tr) if trace else m.score()
