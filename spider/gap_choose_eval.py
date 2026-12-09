"""The spider's radii with a CHOOSER (neurons/, typed inhibitory ring) stacked on the GAP ring (thread "Add neuron types", 2026-12-09).
The GAP eye rings (spider/gap_school.py v4) light every near-widest gap, so their arrow points between them and webs bundle
(LOG 2026-12-09 08:50). Here the gap ring's column read-outs are the field the chooser ring hears (both rings tick together, THINK ticks
per hub visit; the chooser is released, i.e. its state reset, between visits). The pick is the chooser's arrow over its last 10 ticks.
CFIELD=gap (shelf gap ring -> chooser) | dist (scaffold: a hand distance field, each column's angle to the nearest radius / 90 deg, clipped
to 1 -> chooser; tests the chooser alone) | none (the gap ring alone, as gap_eval.py). Stop: the hand rule (widest gap < 36 deg), so only
"where" is tested, as gap_eval STOP=hand.
  CFIELD=gap GAP=gap_eye_avg_s2 CHOOSER=chooser_i4pool_colsum_wta_s1_cont MS=1,2 FRAMES=500-509 python spider/gap_choose_eval.py"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); NEU = os.path.join(HERE, '..', 'neurons')
for p in (HERE, LIB, NEU):
    if p not in sys.path: sys.path.insert(0, p)
os.environ.setdefault('ARCH', 'eye')
import web as W, lib, gap_school as G, gap_eval as GE, typed as TY
torch.set_num_threads(1)
FIELD, GAP, CHOOSER = os.environ.get('CFIELD', 'gap'), os.environ.get('GAP', 'gap_eye_avg_s2'), os.environ.get('CHOOSER', 'chooser_i4pool_colsum_wta_s1_cont')
CNORM = int(os.environ.get('CNORM', '0'))     # diagnostic: divide the field by its own max (a hand contrast normalization)
THINK, NRING, GAIN = int(os.environ.get('THINK', '40')), int(os.environ.get('NRING', '16')), float(os.environ.get('GAIN', '1.0'))


def dist_field(dirs, N):
    ph = 2 * np.pi * np.arange(N) / N
    if not len(dirs): return np.ones(N)
    dd = np.abs(np.remainder(ph[None] - np.asarray(dirs)[:, None] + np.pi, 2 * np.pi) - np.pi).min(0); return np.clip(dd / (np.pi / 2), 0, 1)


class ChooseRing:
    def __init__(self, m, rng):
        self.gap = GE.GapRing(lib.load(GAP), NRING, m, rng) if FIELD in ('gap', 'none') else None
        self.cp = torch.load(f'{NEU}/runs/{CHOOSER}.pt') if FIELD != 'none' and CHOOSER != 'argmax' else None; self.m, self.rng = m, rng; self.N = NRING; self.m_last = None

    @torch.no_grad()
    def feel(self, dirs_body):
        x = torch.tensor(G.touch(dirs_body, self.N), dtype=torch.float32)[None]
        C = TY.TypedRing(self.cp, self.N, self.m, np.random.default_rng(int(self.rng.integers(1 << 30))), 1) if self.cp is not None else None
        acc = []
        for t in range(THINK):
            if self.gap is not None: f = self.gap.eye_step(x)[None]
            else: f = torch.tensor(dist_field(dirs_body, self.N), dtype=torch.float32)[None]
            if CNORM: f = f / f.max().clamp(min=1e-3)
            if CHOOSER == 'argmax' and FIELD != 'none':                 # reference: a one-column bump at the field's argmax (no hysteresis)
                o = torch.zeros_like(f); o[0, int(f[0].argmax())] = 1.0
            else: o = C.step(GAIN * f[..., None]) if C is not None else f
            if t >= THINK - 10: acc.append(o[0])
        self.m_last = G.arrow(torch.stack(acc).mean(0)).numpy(); return self.m_last


def main():
    os.environ['STOP'] = 'hand'; GE.STOP = 'hand'
    a, b = os.environ.get('FRAMES', '500-509').split('-'); frames = range(int(a), int(b) + 1); MS = [float(v) for v in os.environ.get('MS', '1,2').split(',')]
    rows = []; t0 = time.time(); kf = GE.keep_factory()
    for fs in frames:
        for m in MS:
            rng = np.random.default_rng(fs * 10 + int(10 * m))
            sp = GE.GapSpider(ChooseRing(m, rng), W.frame(fs), W.seer_factory(), kf, np.random.default_rng(fs)); sp.run()
            r = dict(field=FIELD, gap=GAP, chooser=CHOOSER, m=m, frame=fs, **W.measure(sp)); rows.append(r)
            print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}), f'{time.time() - t0:.0f}s', flush=True)
    tag = os.environ.get('TAG', f'{FIELD}_{CHOOSER if FIELD != "none" else GAP}')
    out = f'{HERE}/results/gap_choose_{tag}.json'; json.dump(rows, open(out, 'w'), indent=1); print('wrote', out)


if __name__ == '__main__':
    main()
