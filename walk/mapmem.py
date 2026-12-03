"""Transplant of a school-trained memory lobe into the wall world (REVIEW 2026-12-03 12:00; owner's "foundational memory lobe").
  LONG=28 python mapmem.py
The memory lobe comes from the "which side is good today" school (memschool.py, school `bandit`) and is used FROZEN and unchanged.
It never saw a wall, a body or a trip. What is hand-wired here is only the plumbing between its sockets and the wall world:
  ask      at the start of every trip the lobe's "answer now" socket is pulsed; its answer (left / right) is the side of the
           home-goal line on which to go round the wall.
  act      while an antenna feels the wall (or did within the last second) and the wall is not yet passed, the target is shifted
           SHIFT (70) degrees to that side in the navigating brain's eyes (frozen brain_3). Otherwise the brain just heads for the target.
  tell     when the wall is passed, the lobe is told what it chose and "found food" if that took less than FAST (s) since the
           trip began, else "found nothing".
  mirror   every navigating brain turned out to dodge walls to ONE side only (brain 1 right; brains 2 and 3 left; 12 worlds each). So to go
           round on the right, brain_3 is used as its own mirror image (left and right senses swapped, command negated).
Between these moments the lobe ticks in silence (every 0.1 s), as in its school.
World: maplobe.py's pocket wall with the long end LONG (28) m; which side is short is random. 60 s episodes.
Conditions: memory lobe; the same with its state wiped at the start of every trip; a random side every trip; always left;
an oracle that always takes the short side. Measures: trips, time of trips 1-4 (all worlds), share of trips 2+ on the short side.
Outputs results/mapmem.json."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, brain as B, maplobe as M, memschool as MS
from crawl_target import LegGain
E = os.environ.get
DT, SHIFT, FAST = crawl.DT, np.deg2rad(float(E('SHIFT', '70'))), float(E('FAST', '9'))


class Mem:
    """Wraps a frozen school lobe: tick it with socket inputs, read left/right."""
    def __init__(self, path):
        z = torch.load(path, map_location='cpu', weights_only=False); c = z['cfg']; self.ni = c.get('ni', 7)
        self.lobe = MS.Lobe(c['cell'], c['n'], self.ni, c.get('no', 2)); self.lobe.load_state_dict(z['state']); self.lobe.eval(); self.reset()

    def reset(self): self.h = torch.zeros(1, self.lobe.n)

    def tick(self, **on):
        x = torch.zeros(1, self.ni)
        for k in on: x[0, dict(ask=2, food=3, nothing=4, chose_left=5, chose_right=6)[k]] = 1
        with torch.no_grad(): self.h = self.lobe.step(x, self.h); o = self.lobe.out(self.h)[0, :2]
        return +1 if o[0] > o[1] else -1                       # +1 = left of the home->goal line


def run(policy, seed, mem=None, body='dot', legs=None, secs=60, nav=None, nt=None, record=False):
    """policy: 'mem', 'mem_wipe', 'random', 'left', 'oracle'."""
    rng = np.random.default_rng(int(seed) + 21); G, obs, short = M.world(rng); steps = int(secs / DT); u_ax = G / np.hypot(*G); xw = float((obs[:, :2] @ u_ax).max()); prng = np.random.default_rng(int(seed) + 77)
    if body == 'legs':
        env = crawl.Crawler(6); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env)
    if mem is not None: mem.reset()
    pos, th, c, T, goal = np.zeros(2), 0.0, 0.0, G, 1.0; trips, times, sides, t0, passed, felt, side, tr, touch = 0, [], [], 0, False, -1e9, 0, [], 0
    ptimes = []

    def choose():
        if policy == 'left': return 1
        if policy == 'oracle': return short
        if policy == 'random': return int(prng.choice([-1, 1]))
        if policy == 'mem_wipe': mem.reset()
        return mem.tick(ask=True)
    side = choose(); sides.append(side)
    for t in range(steps):
        if mem is not None and t % 5 == 4: mem.tick()                                           # silence, 0.1 s
        x5 = B.senses(pos, th, T, obs)
        if x5[2:].max() > 0: felt = t
        if not passed and (t - felt) * DT < 1.0:
            d = T - pos; a = SHIFT * side * goal; ca, sa = np.cos(a), np.sin(a); x5 = B.senses(pos, th, pos + np.array([ca * d[0] - sa * d[1], sa * d[0] + ca * d[1]]), obs)
        u = nav.act(nt, x5) if (side * goal > 0 or passed) else -nav.act(nt, x5[[1, 0, 4, 3, 2]])       # mirror image of the brain to go round on the right
        if body == 'dot':
            c += (u - c) * DT / B.TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, B.CMD, B.YAW) * DT; pos = pos + np.interp(ac, B.CMD, B.SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); pos, th = env.pos, env.th
        pos, hit = B.push_out(pos, obs); touch += hit
        if body == 'legs': env.pos = pos
        xa = float(pos @ u_ax)
        if not passed and ((goal > 0 and xa > xw + 1.5) or (goal < 0 and xa < xw - 8.5)):
            passed = True; ptimes.append(((t - t0) * DT, side == short))
            if mem is not None: fb = {'chose_left' if side > 0 else 'chose_right': True, 'food' if (t - t0) * DT < FAST else 'nothing': True}; mem.tick(**fb); mem.tick(**fb)
        if np.hypot(*(T - pos)) < M.REACH:
            trips += 1; times.append((t - t0) * DT); t0 = t; goal = -goal; T = G if goal > 0 else np.zeros(2); passed = False; felt = -1e9; side = choose(); sides.append(side)
        if record: tr.append((pos.copy(), th, side, T.copy()))
    out = dict(trips=trips, times=times, sides=sides[:max(trips, 1)], short=short, touch=touch / steps, ptimes=ptimes)
    if record: out.update(trace=tr, obs=obs, goal=G)
    return out


def test(policy, seeds, **kw):
    r = [run(policy, s, **kw) for s in seeds]; tt = lambda k: [q['times'][k] for q in r if len(q['times']) > k]
    later = [s == q['short'] for q in r for s in q['sides'][1:q['trips']]]; first = [q['sides'][0] == q['short'] for q in r if q['trips'] > 0]
    return dict(trips=float(np.mean([q['trips'] for q in r])), trip_time=[float(np.mean(tt(k))) if tt(k) else None for k in range(5)], trip_n=[len(tt(k)) for k in range(5)],
                short_side_first_trip=float(np.mean(first)) if first else None, short_side_later_trips=float(np.mean(later)) if later else None, touch=float(np.mean([q['touch'] for q in r])), n=len(r))


def main():
    z = np.load(f'{HERE}/runs/brain_3.npz'); nav = B.Brain(int(z['H'])); nt = z['theta']; N = int(E('N', '40')); S = range(500_000, 500_000 + N); out = {}; t0 = time.time(); kw = dict(nav=nav, nt=nt)
    show = lambda k, q: print(f"{k:22s} trips {q['trips']:.2f}  trip times {[None if x is None else round(x, 1) for x in q['trip_time']]} (n {q['trip_n']})  short side: first trip {q['short_side_first_trip']}, later trips {q['short_side_later_trips']}  {time.time() - t0:.0f}s", flush=True)
    for p in ('oracle', 'left', 'random'): out[p] = test(p, S, **kw); show(p, out[p])
    for cell in ('gate', 'ring', 'dense'):
        for s in (1, 2, 3):
            m = Mem(f'{HERE}/runs/mem_bandit_{cell}_{s}.pt'); out[f'mem_{cell}_{s}'] = test('mem', S, mem=m, **kw); show(f'mem_{cell}_{s}', out[f'mem_{cell}_{s}'])
            if s == 1: out[f'mem_{cell}_{s}_wiped'] = test('mem_wipe', S, mem=m, **kw); show(f'mem_{cell}_{s}_wiped', out[f'mem_{cell}_{s}_wiped'])
    m = Mem(f'{HERE}/runs/mem_bandit_gate_1.pt')
    for ls in (1, 2, 3): out[f'mem_gate_1_legs{ls}'] = test('mem', range(500_000, 500_010), mem=m, body='legs', legs=np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta'], **kw); show(f'mem_gate_1_legs{ls}', out[f'mem_gate_1_legs{ls}'])
    json.dump(dict(config=dict(long=M.LONG, shift_deg=float(np.rad2deg(SHIFT)), fast=FAST, n=N, secs=60), test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/mapmem{E("TAG", "")}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
