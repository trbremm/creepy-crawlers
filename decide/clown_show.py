"""A show of many tricks (decide/PLAN.md step 12, second try). Log 2026-12-09.

The first clown world (decide/clown.py, one trick per world) did not pay for choosing the grain: one fixed grain beat every adaptive rule,
even a hand that knew the true distance. What limits a lone trick is the heading, which only small corrections find. People in the clown
exercise guess a FULL action when they have a hypothesis (they saw a trick like it before) and probe when they do not. So: a show.

Each world has KFAM familiar spots; each of EPIS episodes draws its goal from them with probability PFAM (else a new spot). Starts vary.
The bug knows where it stands (scaffold for path integration) and remembers where it found the goal before (scaffold place memory: exact
spots with counts). Hands, all with the same search underneath (warmth-angle turning, grain BASE):
  search : no memory (the baseline).
  chunk  : memory gives the first heading only; attempts stay BASE long (always probing the remembered way).
  full   : memory gives a full guess: walk straight to the remembered spot in one attempt, then listen; if not there, search from there.
  trust  : full guess only while guesses have been paying (trust counter: +1 when a guess hits, -1 when it misses; guess when trust >= 0);
           else the chunked way. This is where a dopamine-like prediction error will go (step 14).
TRACE BACK (owner 21:58: "when short steps reach a goal, trace back and create a shorter path to be used as a higher abstraction"):
  with DOOR=1 every trick starts at the same entrance and the thorns stay put. The bug knows NOTHING of where it is; it only adds up its
  own steps (path integration with heading noise PIN rad/tick and a per-trick compass drift PDRIFT rad). When the probes reach the goal,
  the whole wandering path is folded into one act: the net step from the door (the trace-back). That chunk is stored (merged with a
  near one, weighted by counts: reuse refines it). Hands: trace (always walk the most-used chunk first), tracetrust (only while it pays).
  python decide/clown_show.py -> decide/results/clown_show{TAG}.json"""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('JUDGE_ALL', '1'); os.environ.setdefault('TURN', 'acos')
import clown as C
E = C.E
KFAM, EPIS, PFAM, BASE = E('KFAM', 2), E('EPIS', 12), E('PFAM', 0.7), E('BASE', 16)
TTH = E('TTH', 0)   # trust threshold for a full guess
PMIX = E('PMIX', 0)
DOOR, PIN, PDRIFT, MERGE = E('DOOR', 0), E('PIN', 0.05), E('PDRIFT', 0.05), E('MERGE', 1.5)   # 1: half the worlds repeat a lot (PFAM .95), half rarely (.15): a fixed habit cannot suit both


class Mem(C.Hand):
    def __init__(self, W, w, mode, mem, trust):
        super().__init__(W, 'chunk', lmin=BASE, lmax=BASE); self.w, self.how, self.mem, self.trust = w, mode, mem, trust
        self.guess = np.zeros(W, bool); self.glen = np.zeros(W); self.first = True

    def act(self, heard, th):
        if self.first:                                     # episode start: aim at the most-found remembered spot
            self.first = False; th = th.copy()
            for i in range(self.W):
                if self.how == 'search' or not self.mem[i]: continue
                spot = max(self.mem[i], key=lambda m: m[1])[0]; v = spot - (0 if self.how.startswith('trace') else self.w.p[i]); th[i] = math.atan2(v[1], v[0])
                full = self.how in ('full', 'trace') or (self.how in ('trust', 'tracetrust') and self.trust[i] >= TTH)
                if full: self.L[i] = max(1, round(np.hypot(*v) / (C.V * C.DT))); self.guess[i] = True; self.glen[i] = self.L[i] * C.DT
            self.w.th = th
        was_listen = self.phase == 1
        move, th = super().act(heard, th)
        back = was_listen & (self.phase == 0)   # an attempt just ended (listen over): guesses go back to BASE
        self.L = np.where(back, BASE, self.L); self.guess &= ~back
        return move, th


def show(how, wseeds, rng_seed=0):
    W = len(wseeds); g = [np.random.default_rng(s + 777) for s in wseeds]
    disc = lambda r, rr: (lambda a, d: np.array([d * math.cos(a), d * math.sin(a)]))(r.uniform(0, 2 * math.pi), rr * math.sqrt(r.uniform(0, 1)))
    pf = [(0.95 if r.uniform() < 0.5 else 0.15) if PMIX else PFAM for r in g]
    fam = [[disc(r, 0.8 * C.R) for _ in range(KFAM)] for r in g]; door = thorns = None
    if DOOR:
        door = [disc(r, 0.9 * C.R) for r in g]
        thorns = [[disc(r, 0.85 * C.R) for _ in range(C.NTHORN)] for r in g]
        for i, r in enumerate(g):                              # thorns off the door and the familiar spots
            for k in range(C.NTHORN):
                while min(np.hypot(*(thorns[i][k] - q)) for q in [door[i]] + fam[i]) < C.THORN_R + 1.0: thorns[i][k] = disc(r, 0.85 * C.R)
        fam = [[f if np.hypot(*(f - door[i])) > 6.0 else door[i] + 6.0 * (f - door[i]) / max(np.hypot(*(f - door[i])), 1e-6) for f in fam[i]] for i in range(W)]
        fam = [[f * min(1, 0.85 * C.R / max(np.hypot(*f), 1e-6)) for f in fs] for fs in fam]
    mem = [[] for _ in range(W)]; trust = np.zeros(W); out = []
    for e in range(EPIS):
        goals = [fam[i][r.integers(KFAM)] if r.uniform() < pf[i] else disc(r, 0.8 * C.R) for i, r in enumerate(g)]
        w = C.Clown([s * 1000 + e for s in wseeds], goals=goals, start=door, thorns=thorns); b = Mem(W, w, how, mem, trust); heard = np.zeros(W); tried = b.guess.copy()
        pi = np.zeros((W, 2)); drift = np.array([r.normal(0, PDRIFT) for r in g]); trace = how.startswith('trace')
        for _ in range(int(C.SECS / C.DT)):
            m, th = b.act(heard, w.th); tried |= b.guess; p0 = w.p.copy(); heard, pain = w.step(m, th)
            dp = w.p - p0; a = drift + np.array([r.normal(0, PIN) for r in g]); ca, sa = np.cos(a), np.sin(a)
            pi += np.stack([ca * dp[:, 0] - sa * dp[:, 1], sa * dp[:, 0] + ca * dp[:, 1]], 1) * (~w.done | (w.tdone == w.t * C.DT))[:, None]
            if w.done.all(): break
        s = w.score()
        for i in range(W):
            if s['reached'][i]:
                spot = pi[i].copy() if trace else w.goal[i].copy()     # trace-back: the whole wandering path folded into one net step
                for m in mem[i]:
                    if np.hypot(*(m[0] - spot)) < (MERGE if trace else 1.0):
                        if trace: m[0] = (m[0] * m[1] + spot) / (m[1] + 1)   # reuse refines the chunk
                        m[1] += 1; break
                else: mem[i].append([spot, 1])
        # a guess paid if the goal was within reach of the remembered spot
        for i in range(W):
            if tried[i]: trust[i] = np.clip(trust[i] + (1 if s['reached'][i] and s['time'][i] <= b.glen[i] + 1.0 else -1), -3, 3)
        out.append(dict(time=s['time'], reached=s['reached'], pain=s['pain']))
    T = np.stack([o['time'] for o in out]); P = np.stack([o['pain'] for o in out]); Rr = np.stack([o['reached'] for o in out])
    return dict(how=how, time=float(T.mean()), time_late=float(T[EPIS // 2:].mean()), reached=float(Rr.mean()), pain_s=float(P.mean()),
                sem=float(T.mean(0).std() / math.sqrt(W)))


if __name__ == '__main__':
    W0, NW = E('W0', 9000), E('WORLDS', 64); seeds = list(range(W0, W0 + NW)); res = []
    for how in os.environ.get('HOWS', 'search,chunk,full,trust').split(','):
        r = show(how, seeds); r.update(DOOR=DOOR, PIN=PIN, PDRIFT=PDRIFT, PFAM='mix' if PMIX else PFAM, KFAM=KFAM, BASE=BASE); res.append(r); print(json.dumps(r), flush=True)
    json.dump(res, open(os.path.join(HERE, 'results', f'clown_show{os.environ.get("TAG", "")}.json'), 'w'), indent=1)
