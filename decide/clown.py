"""The clown world (owner 12-09 18:55: "the clown exercise of reaching a goal with the feedback of the audience ... how people decided on
attempts, particularly their granularity, guessing full actions vs probing small actions"; 18:57 "We might need pain"; 18:59 "And dopamine").
decide/PLAN.md step 12. Log 2026-12-09.

A bug on a floating disc (radius R) must reach a hidden spot (radius GOAL). It cannot see it. The only guide is the AUDIENCE: each tick a
warmer/colder signal (how much closer the bug got this tick, in units of a full step), noisy (NOISE) and late (LAG ticks). THORN patches
(hidden too) hurt: pain each tick inside, and the bug is slowed there.

An ATTEMPT = walk L ticks on one heading (committed: no reaction meanwhile), then stand LISTEN ticks to hear the audience's late reaction
to the whole walk. Then: warmer -> keep the heading, colder -> turn (90 deg either way; 180 if strongly colder). The GRAIN is L.
Hand strategies (baselines; the brains to come replace them): probe (L small), chunk (L big), adaptive (L doubles after warmer, halves after
colder, within [LMIN, LMAX]).
  python decide/clown.py -> decide/results/clown_baselines.json (time to the goal, pain, over WORLDS fresh worlds from W0)"""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda k, d: type(d)(os.environ.get(k, d))
R, GOAL, V, DT, SECS = 8.0, E('GOAL', 0.6), 1.0, 0.1, E('SECS', 120.0)
LAG, NOISE, LISTEN = E('LAG', 6), E('NOISE', 1.0), E('LISTEN', 8)
SSPREAD = E('SSPREAD', 1.0)   # per-world size S = SSPREAD**u, u in [-1, 1]: disc, goal, thorns and start distance all scale by S (big tricks and small tricks)
NSPREAD = E('NSPREAD', 1.0)   # per-world noise = NOISE * NSPREAD**u, u uniform in [-1, 1] (a quiet or a rowdy audience)
TURN, CKEEP, CGROW = E('TURN', '90'), E('CKEEP', 0.7), E('CGROW', 0.85)   # turn rule: '90' (+-90, 180 if strongly colder) or 'acos'
TJIT = E('TJIT', 0.0)   # turn jitter (rad): breaks the lattice a 90-degree turner walks
GROW, LOUDC = E('GROW', 1.5), E('LOUDC', 4.0)
HOT, HOTR = E('HOT', 0.0), E('HOTR', 4.0)   # the crowd gets louder near the goal: warmth x (1 + HOT * max(0, 1 - d/HOTR))
JUDGE_ALL = E('JUDGE_ALL', 0)  # 1: judge on everything heard from the walk's start to the listen's end
NTHORN, THORN_R, THORN_V = E('NTHORN', 5), 1.0, 0.3


class Clown:
    def __init__(self, seeds, goals=None, start=None, thorns=None):
        self.W = W = len(seeds); self.rng = [np.random.default_rng(int(s)) for s in seeds]
        disc = lambda g, r: (lambda a, d: np.array([d * math.cos(a), d * math.sin(a)]))(g.uniform(0, 2 * math.pi), r * math.sqrt(g.uniform(0, 1)))
        self.S = S = SSPREAD ** np.array([g.uniform(-1, 1) for g in self.rng])
        self.goal = np.stack([disc(g, 0.8 * R * S[i]) for i, g in enumerate(self.rng)]); self.p = np.zeros((W, 2))
        if goals is not None: self.goal = np.array(goals, float)          # a show: some tricks come back (decide/clown_show.py)
        self._start, self._thorns = start, thorns
        for i, g in enumerate(self.rng):
            while True:
                self.p[i] = disc(g, 0.9 * R * S[i])
                if np.hypot(*(self.p[i] - self.goal[i])) > 6.0 * S[i]: break
        self.thorn = np.stack([np.stack([disc(g, 0.85 * R * S[i]) for _ in range(NTHORN)]) for i, g in enumerate(self.rng)])
        for i in range(W):                                  # no thorn on the goal or the start
            for k in range(NTHORN):
                while min(np.hypot(*(self.thorn[i, k] - self.goal[i])), np.hypot(*(self.thorn[i, k] - self.p[i]))) < (THORN_R + 1.0) * S[i]: self.thorn[i, k] = disc(self.rng[i], 0.85 * R * S[i])
        if self._start is not None: self.p = np.array(self._start, float).copy()        # a fixed entrance (the stage door)
        if self._thorns is not None: self.thorn = np.array(self._thorns, float).copy()
        self.th = np.array([g.uniform(0, 2 * math.pi) for g in self.rng]); self.t = 0; self.done = np.zeros(W, bool); self.tdone = np.full(W, SECS)
        self.noise = NOISE * NSPREAD ** np.array([g.uniform(-1, 1) for g in self.rng])
        self.pain_ticks = np.zeros(W); self.pipe = [np.zeros(W) for _ in range(LAG)]; self.d = self.dist()

    def dist(self): return np.hypot(*(self.p - self.goal).T)

    def step(self, move, turn=None):
        """move [W] bool (walk this tick on heading th), turn [W] new heading or None. -> (audience [W] (LAG ticks late), pain [W] now)"""
        if turn is not None: self.th = turn
        inth = (np.hypot(*(self.p[:, None] - self.thorn).transpose(2, 0, 1)) < THORN_R * self.S[:, None]).any(1)
        v = np.where(inth, THORN_V, V) * (move & ~self.done)
        self.p = self.p + (v * DT)[:, None] * np.stack([np.cos(self.th), np.sin(self.th)], 1)
        r = np.hypot(*self.p.T); out = r > R * self.S; self.p[out] *= (R * self.S[out] / r[out])[:, None]   # the rim: a wall
        d = self.dist(); warm = (self.d - d) / (V * DT) * (1 + HOT * np.clip(1 - d / (HOTR * self.S), 0, None)); self.d = d
        self.pipe.append(warm + self.noise * np.array([g.standard_normal() for g in self.rng])); heard = self.pipe.pop(0)
        pain = (inth | out) & move & ~self.done; self.pain_ticks += pain
        self.t += 1; hit = (d < GOAL * self.S) & ~self.done; self.tdone = np.where(hit, self.t * DT, self.tdone); self.done |= hit
        return heard, pain.astype(float)

    def score(self): return dict(time=self.tdone.copy(), rel=self.tdone / self.S, reached=self.done.astype(float), pain=self.pain_ticks * DT)


class Hand:
    """attempt loop with grain L: walk L, listen LISTEN, judge the heard sum over the attempt, keep or turn. mode: probe/chunk/adaptive"""
    def __init__(self, W, mode, lmin=E('LMIN', 2), lmax=E('LMAX', 32), l0=None, seed=0):
        self.W, self.mode, self.lmin, self.lmax = W, mode, lmin, lmax; self.rng = np.random.default_rng(seed)
        self.L = np.full(W, {'probe': lmin, 'chunk': lmax}.get(mode, l0 or E('L0', 8)), float); self.was_warm = np.zeros(W, bool); self.phase = np.zeros(W, int); self.k = np.zeros(W, int); self.acc = np.zeros(W); self.n = np.zeros(W)

    def act(self, heard, th):
        """phase 0: walking (k ticks so far), phase 1: listening. Returns (move, new heading)"""
        move = self.phase == 0; th = th.copy(); self.th0 = th.copy()
        self.acc += heard; self.n += 1
        self.k += 1; endwalk = (self.phase == 0) & (self.k >= self.L); endlisten = (self.phase == 1) & (self.k >= LISTEN)
        self.phase = np.where(endwalk, 1, self.phase); self.k = np.where(endwalk, 0, self.k)
        if endlisten.any():
            mean = self.acc / np.maximum(self.n, 1); warm = mean > 0
            if TURN == 'acos':             # the warmth says how far off the heading was: c ~ cos(error); turn by that much, random side
                c = np.clip(mean * self.n / np.maximum(self.L, 1), -1, 1); self.c = np.where(endlisten, c, getattr(self, 'c', np.zeros(self.W)))
                warm = c > CKEEP; turn = np.arccos(c) * self.rng.choice([-1, 1], self.W)
            else: turn = np.where(mean < -0.5, math.pi, (math.pi / 2) * self.rng.choice([-1, 1], self.W))
            th = np.where(endlisten & ~warm, th + turn + TJIT * self.rng.uniform(-1, 1, self.W), th)
            if self.mode == 'conf':        # grain from confidence: a clearly good heading -> longer guesses; a bad one -> back to probing
                self.L = np.where(endlisten, np.clip(np.where(c > CGROW, self.L * GROW, np.where(c < CKEEP, self.lmin, self.L)), self.lmin, self.lmax), self.L)
            if self.mode == 'search':      # passed it (warm then cold): turn back with half the grain; cold again: turn 90; warm: grow
                back = endlisten & ~warm & self.was_warm; side = endlisten & ~warm & ~self.was_warm
                th = np.where(back, self.th0 + math.pi, np.where(side, self.th0 + (math.pi / 2) * self.rng.choice([-1, 1], self.W), th))
                self.L = np.where(back, self.L / 2, np.where(endlisten & warm, self.L * GROW, self.L)); self.L = np.clip(self.L, self.lmin, self.lmax)
                self.was_warm = np.where(endlisten, warm, self.was_warm)
            if self.mode == 'loud':        # grain from how loud the crowd was: quiet -> long guesses, loud -> small probes
                self.L = np.where(endlisten, np.clip(LOUDC / np.maximum(np.abs(mean), 1e-3), self.lmin, self.lmax), self.L)
            if self.mode == 'adaptive': self.L = np.where(endlisten, np.clip(np.where(warm, self.L * 2, self.L / 2), self.lmin, self.lmax), self.L)
            self.phase = np.where(endlisten, 0, self.phase); self.k = np.where(endlisten, 0, self.k)
            self.acc = np.where(endlisten, 0, self.acc); self.n = np.where(endlisten, 0, self.n)
        if endwalk.any() and not JUDGE_ALL: self.acc = np.where(endwalk, 0, self.acc); self.n = np.where(endwalk, 0, self.n)   # listen to what comes back after the walk
        return move, th


def run(make, seeds):
    w = Clown(seeds); b = make(w.W); heard = np.zeros(w.W)
    for _ in range(int(SECS / DT)):
        move, th = b.act(heard, w.th); heard, pain = w.step(move, th)
        if hasattr(b, 'feel'): b.feel(pain)
        if w.done.all(): break
    return w.score()


if __name__ == '__main__':
    W0, NW = E('W0', 9000), E('WORLDS', 256); seeds = list(range(W0, W0 + NW)); out = []
    for mode, ls in (('probe', (1, 2, 4)), ('chunk', (8, 16, 32, 64)), ('adaptive', (None,)), ('search', (None,)), ('loud', (None,))) + ((('conf', (None,)),) if TURN == 'acos' else ()):
        for l in ls:
            mk = (lambda W, mode=mode, l=l: Hand(W, mode, lmin=l, lmax=l) if l else Hand(W, mode))
            s = run(mk, seeds); r = dict(mode=mode, L=l or f'{E("LMIN", 2)}-{E("LMAX", 32)}', time=float(s['time'].mean()), rel=float(s['rel'].mean()), reached=float(s['reached'].mean()),
                                         pain_s=float(s['pain'].mean()), time_sem=float(s['time'].std() / math.sqrt(NW)))
            out.append(r); print(json.dumps(r), flush=True)
    json.dump(out, open(os.path.join(HERE, 'results', f'clown_baselines{os.environ.get("TAG", "")}.json'), 'w'), indent=1)
