"""KEEP school: a new shelf cell that holds a spacing from a thread on its right (the orb web's capture spiral; spider/web.py, LOG 2026-12-08
23:39). Field port, as every library cell: [F(side feel, front feel), P, P], steer = arrow x of slice 1 (s > 0 = left). Averaged links,
schooled at mixed density (AVG rule of library/school.py: every batch at m in 0.5-3 copies per point, jitter 0.05, links divided by m).
Teacher: web.keep_teacher, one tick late (the port lag, as v3 parts). Data: feel sequences from spiral laps on random frames, DAgger:
round 0 rolled out by the teacher with steer noise, rounds 1-2 rolled out by the part itself (the teacher labels what it should have done).
  SEED=1 python spider/keep_school.py -> library/parts/keep_avg_s<seed>.{pt,json}, spider/results/keep_school_s<seed>.json"""
import os, sys, json, time, math
os.environ['AVG'] = os.environ.get('AVG', '1')                        # AVG=0: summed-links control arm (not for the shelf)
os.environ.setdefault('JOB', 'keep')
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); sys.path.insert(0, HERE); sys.path.insert(0, LIB)
import school as SC, lib, port as PT, web as W
torch.set_num_threads(1)
SEED, STEPS, ROUNDS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '1000')), int(os.environ.get('ROUNDS', '3'))
LAY, OUTS = (['P', 'F', 'P', 'P'], [2]) if os.environ.get('LAYV') == 'big' else (['F', 'P', 'P'], [1])   # LAYV=big: a slice on each side of the field
NFR = int(os.environ.get('NFR', '12'))
VER = os.environ.get('VER', '')                                   # '_v2': teacher-mixed DAgger (BETAS per round), 4 rounds
MSV = os.environ.get('MSV', '')                                   # e.g. '1,2,3': densities of the mixed school (default 0.5-3)
CURR = int(os.environ.get('CURR', '0'))                            # steps at density 1 before mixing (round 0 only)
TAG = ('_c13' if MSV else '') + ('_big' if os.environ.get('LAYV') == 'big' else '') + ('_avg' if os.environ['AVG'] == '1' else '_sum')
BETAS = [0.5, 0.25, 0.1] if VER == '_v2' else []


class CellKeeper:
    """the part run in the world (plain port.Strip = the averaged rule at density 1; or a DenseStrip at density m)"""
    def __init__(self, p, m=1.0, rng=None):
        import density as DN
        slots = [None if s == 'F' else p for s in LAY]
        self.st = PT._PlainStrip(slots) if (m == 1.0 and hasattr(PT, '_PlainStrip')) else (PT.Strip(slots) if m == 1.0 else DN.DenseStrip(slots, m, True, rng or np.random.default_rng(0)))
        self.h = self.st.zeros(1)

    @torch.no_grad()
    def __call__(self, f):
        self.h, ar = self.st.step(self.h, torch.tensor([[[float(f[0]), float(f[1])]]])); return float(ar[0, OUTS[0], 0])


class Mixed:
    """v2: the part always runs (its state moves on), but on a share BETA of ticks the teacher's steer is the one acted on, so DAgger
    sees the part's own errors without every rollout ending at the frame on the first lap"""
    def __init__(self, cell, beta, rng): self.cell, self.beta, self.rng = cell, beta, rng

    def __call__(self, f):
        s = self.cell(f); return float(W.keep_teacher(f)) if self.rng.random() < self.beta else s


def rollouts(keeper_fn, frames, rng, noise=0.0, maxspiral=3000):
    """spiral laps on the given frames; radii laid by the hand pick + shelf Seer as web.py. Returns feel sequences [n, T, 2]"""
    X = []
    for fs in frames:
        sp = W.Spider(W.frame(fs), W.seer_factory(), keep_fn_noisy(keeper_fn, noise, rng), np.random.default_rng(fs), max_ticks=6000 + maxspiral).run(record=True)
        f = np.array([tr[1] for tr in sp.track], np.float32)
        if len(f) > 101: X.append(f)                                   # failed spirals count too (DAgger needs them) if long enough for a window
    return X


def keep_fn_noisy(keeper_fn, noise, rng):
    def make():
        k = keeper_fn(); state = dict(b=0.0)
        def go(f):
            state['b'] = 0.95 * state['b'] + noise * rng.standard_normal(); return k(f) + state['b']
        return go
    return make


def windows(X, B, T, rng):
    X = [x for x in X if len(x) > T]; out = []
    for _ in range(B):
        x = X[int(rng.integers(len(X)))]; t0 = int(rng.integers(0, len(x) - T)); out.append(x[t0:t0 + T])
    return torch.tensor(np.stack(out))


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 5); net = SC.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01)
    t0 = time.time(); hist = []; frames = lambda r: [1000 * SEED + 100 * r + i for i in range(NFR)]
    X = rollouts(W.keep_hand, frames(0), rng, noise=0.04); print(f'keep s{SEED} round 0 data: {len(X)} spirals, {sum(len(x) for x in X)} ticks {time.time() - t0:.0f}s', flush=True)
    for r in range(ROUNDS):
        for step in range(1, STEPS + 1):
            if os.environ['AVG'] == '1': SC.MS_AVG = [1.0] if (r == 0 and step <= CURR) else ([float(v) for v in MSV.split(',')] if MSV else [0.5, 0.75, 1.0, 2.0, 3.0])
            x = windows(X, 64, 100, rng); y = SC.late(torch.tensor(W.keep_teacher(x.numpy()), dtype=torch.float32))
            out = SC.cell_run(net.part(), LAY, OUTS, x[:, :, None], PT.NOISE)[..., 0]; loss = ((out[:, 5:] - y[:, 5:]) ** 2).mean()
            opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
            if step % 250 == 0 or step == 1: hist.append(dict(round=r, step=step, loss=round(loss.item(), 5))); print(f'keep s{SEED} round {r} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
        if r < ROUNDS - 1:
            p = net.part(True); beta = BETAS[r] if r < len(BETAS) else 0.0
            X += rollouts(lambda: Mixed(CellKeeper(p), beta, rng), frames(r + 1), rng); print(f'keep s{SEED} round {r + 1} data: {len(X)} spirals {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); lib.save(f'keep{VER}{TAG}_s{SEED}', p, dict(kind='cell', job='keep', seed=SEED, note='saved before the test'))
    with torch.no_grad():
        x = windows(X, 256, 100, np.random.default_rng(999)); y = SC.late(torch.tensor(W.keep_teacher(x.numpy()), dtype=torch.float32))
        out = SC.cell_run(p, LAY, OUTS, x[:, :, None])[..., 0]; rmse = float(torch.sqrt(((out[:, 5:] - y[:, 5:]) ** 2).mean()))
    sc = dict(rmse_late1=rmse); print(f'keep s{SEED}: {sc}', flush=True)
    meta = dict(kind='cell', job='keep', seed=SEED, port=dict(slots=LAY, out_slices=OUTS, fields=['(side feeler, front-right feeler), touch = 1 - distance / 1.2 m'], outputs=['steer (s > 0 = left, away from the thread)']),
                school=dict(script='spider/keep_school.py', env=dict(SEED=SEED, VER=VER, AVG=os.environ['AVG'], LAYV=os.environ.get('LAYV', ''), MSV=MSV, CURR=CURR, STEPS=STEPS, ROUNDS=ROUNDS), steps=STEPS, rounds=ROUNDS, teacher='spider/web.py keep_teacher one tick late; DAgger on spiral laps'),
                rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05', scores=sc, ready=None,
                bar='closed loop: builds the capture spiral on 10 fresh frames with no crossings and spacing within 20% of the hand rule (spider/keep_eval.py)',
                log='LOG 2026-12-08 23:39', minutes=round((time.time() - t0) / 60, 1))
    lib.save(f'keep{VER}{TAG}_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/keep_school{VER}{TAG}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
