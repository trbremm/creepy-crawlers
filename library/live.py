"""Live learning in a composed bug (owner, 2026-12-08: "Could live learning be part of this with the new volumes?" ... "Add that after D is done").
One part learns while the bug forages; every other part is frozen. The learning part is leg s2 (walks straight, turns only 37% of its teacher).
Only its 16 biases (`base`) change, so the change stays inside one part, and the port's geometric code is untouched.
Arms (ARM):
  frozen   no learning (control)
  teacher  live DAgger: each tick the reflex rule (bug/handcheck.py) says what the leg should have done for the input it heard (one tick
           earlier, the port lag); one gradient step on the biases through the last update only (no back-propagation through time)
  full     as teacher, but every tensor of the part learns (places, curves, self term, biases), not only the biases
  perturb  no teacher, no gradients: node perturbation. The biases get a random nudge for WIN ticks; reward = forward speed minus the turning
           error (turn rate asked by the steer line vs the body's turn rate); the nudge is kept in proportion to reward above its running mean
Bug: 4 segments, clock + wave invert s2, seek v3 s1, cord relay s1, all 8 legs = the learning part. DAYS food worlds of 60 s in a row (the part
keeps what it learned from day to day). After each day: the turn test (school.leg_walk, steer +-0.5, wave period 16) with the current biases.
  ARM=teacher SEED=1 DAYS=20 python library/live.py   -> library/results/live_<arm>_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib, compose as CP, school as S
import bug as BG, milli as M, crawl as C, seek as SK
from handcheck import teacher
torch.set_num_threads(1)
ARM, SEED, DAYS, PART = os.environ.get('ARM', 'teacher'), int(os.environ.get('SEED', '1')), int(os.environ.get('DAYS', '20')), os.environ.get('PART', 'leg_s2')
LR, SIG, ETA, WIN = float(os.environ.get('LR', '0.01')), float(os.environ.get('SIG', '0.05')), float(os.environ.get('ETA', '0.02')), int(os.environ.get('WIN', '100'))
KTURN, VFWD = 0.0216, 0.04                     # teacher on 4 segments: rad per tick per unit steer; metres per tick walking straight (leg_s2.json)
NS = 4


class LiveLeg(CP.Cell):
    def __init__(self, name, B, arm, rng):
        super().__init__(name, B); self.p = lib.load(name); self.p0 = lib.load(name); self.b = self.p['base'].clone(); self.arm, self.rng = arm, rng
        self.mask = (~self.st.fpt).float(); self.prev_tgt = None; self.xi = torch.zeros(16); self.R, self.Rbar, self.n = 0.0, None, 0
        self.set_base(self.b)

    def set_base(self, b): self.st.base = self.mask * b.repeat(self.st.S)

    def step(self, fields):
        f = fields.numpy(); tgt = np.stack(teacher(f[:, 0, 0], f[:, 1, 0] * C.AMAX, (f[:, 1, 1] + 1) / 2, f[:, 0, 1], np.ones(len(f))), 1)
        if self.arm == 'teacher' and self.prev_tgt is not None:
          with torch.enable_grad():
            b = self.b.clone().requires_grad_(True); base = self.mask * b.repeat(self.st.S); h = self.h
            hn = (1 - PT.ALPHA) * h + PT.ALPHA * torch.tanh(self.st.A * h + h @ self.st.W.T + base)
            out = self.st.arrows(hn)[:, self.outs, 0]; loss = ((out - torch.tensor(self.prev_tgt, dtype=torch.float32)) ** 2).mean(); loss.backward()
            with torch.no_grad(): self.b -= LR * b.grad
            self.set_base(self.b)
        if self.arm == 'full' and self.prev_tgt is not None:       # every tensor of the part learns (places, curves, self term, biases)
          with torch.enable_grad():
            q = {k: v.clone().requires_grad_(True) for k, v in self.p.items()}; st = PT.Strip([None if s == 'F' else q for s in self.lay]); h = self.h
            hn = (1 - PT.ALPHA) * h + PT.ALPHA * torch.tanh(st.A * h + h @ st.W.T + st.base)
            out = st.arrows(hn)[:, self.outs, 0]; loss = ((out - torch.tensor(self.prev_tgt, dtype=torch.float32)) ** 2).mean(); loss.backward()
            with torch.no_grad():
                self.p = {k: (q[k] - LR * q[k].grad).detach() for k in q}; self.p['r'] = self.p['r'].clamp(0.02, 0.98); self.p['z'] = self.p['z'].clamp(0.01, 0.99)
                self.st = PT.Strip([None if s == 'F' else self.p for s in self.lay]); self.b = self.p['base']
        self.prev_tgt = tgt
        with torch.no_grad(): return super().step(fields)

    def reward(self, r):
        """perturb arm: called every tick with the body's reward"""
        if self.arm != 'perturb': return
        self.R += r; self.n += 1
        if self.n < WIN: return
        R = self.R / self.n; self.R, self.n = 0.0, 0
        if self.Rbar is not None: self.b = self.b + ETA * (R - self.Rbar) * self.xi / SIG
        self.Rbar = R if self.Rbar is None else 0.8 * self.Rbar + 0.2 * R
        self.xi = SIG * torch.randn(16, generator=self.g) if hasattr(self, 'g') else SIG * torch.tensor(self.rng.standard_normal(16), dtype=torch.float32)
        self.set_base(self.b + self.xi)


def spec(): return dict(segments=NS, clock=dict(part='wave_invert_s2', n=7), wave=[['wave_invert_s2', NS]], seek='seek_v3_s1', antenna=None,
                        cord=[['relay_s1', NS]], legs=[PART] * (2 * NS))


@torch.no_grad()
def live_day(brain, leg, world_seed):
    rng = np.random.default_rng(world_seed); e = M.Millipede(NS); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = BG.new_food(rng, BG.NFOOD); eaten = 0; th0 = e.th; err = []
    for t in range(int(BG.SECS / C.DT)):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = SK.eyes(head, e.th, food)
        act, s0 = brain.step(eye, e.a, e.h, e.side, e.sg)
        p0, th = e.pos.copy(), e.th; *_, info = e.step(act)
        dth = e.th - th; fwd = float(np.dot(e.pos - p0, [np.cos(th), np.sin(th)])); s_mean = float(np.mean(brain.last_s))
        e_turn = (KTURN * s_mean - dth) / KTURN; err.append(e_turn ** 2); leg.reward(fwd / VFWD - 0.5 * e_turn ** 2)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = BG.new_food(rng, int(hit.sum()))
    return dict(eaten=eaten, turn_err=float(np.mean(err)))


class LiveBrain(CP.Brain):
    def __init__(self, spec, arm, rng):
        super().__init__(spec); self.cells = {PART: LiveLeg(PART, 2 * NS, arm, rng)}; self.last_s = np.zeros(NS)
        orig = self.cord.step
        def cstep(head, _o=orig):
            s = _o(head); self.last_s = s[0].numpy(); return s
        self.cord.step = cstep


def turn_test(leg):
    p = dict(leg.p); p['base'] = leg.b.detach().clone(); out = {}
    for s in (-0.5, 0.0, 0.5): out[f'{s:+.1f}'] = S.leg_walk(p, NS, 16.0, s)
    tr = min(abs(out['+0.5']['heading']) / 5.33, abs(out['-0.5']['heading']) / 5.42); return dict(turn_ratio=tr, straight=out['+0.0']['dist'], **{k: v['heading'] for k, v in out.items()})


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED); brain = LiveBrain(spec(), ARM, rng); leg = brain.cells[PART]; res = []; t0 = time.time()
    tt = turn_test(leg); res.append(dict(day=0, **tt)); print(f'{ARM} s{SEED} day 0: turn ratio {tt["turn_ratio"]:.2f} straight {tt["straight"]:.1f} m', flush=True)
    for d in range(1, DAYS + 1):
        r = live_day(brain, leg, 300000 + 1000 * SEED + d); tt = turn_test(leg)
        res.append(dict(day=d, **r, **tt, bias_change=float((leg.b - leg.p0['base']).norm()), part_change=float(sum((leg.p[k] - leg.p0[k]).norm() ** 2 for k in leg.p0) ** 0.5)))
        print(f'{ARM} s{SEED} day {d}: food {r["eaten"]} turn err {r["turn_err"]:.2f} | test turn ratio {tt["turn_ratio"]:.2f} straight {tt["straight"]:.1f} m | '
              f'bias change {res[-1]["bias_change"]:.3f} {time.time() - t0:.0f}s', flush=True)
    json.dump(dict(arm=ARM, seed=SEED, part=PART, lr=LR, sig=SIG, eta=ETA, win=WIN, days=res), open(f'{HERE}/results/live_{ARM}{os.environ.get("TAG", "")}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
