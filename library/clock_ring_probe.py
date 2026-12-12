"""Clock ring probe (log 2026-12-12, "Direct the pending density fixes"): a ring of 7 slices of a wave-invert part + one field slice, kicked once
(compose.Ring), run 1,500 ticks at density 0.5/1/2/3 on 5 clouds each (fieldpart.CloudStrip, jitter 0.05; cloud 0 at 1x of an old part = exact).
Prints late amplitude / period (ticks) per cloud. Design period is 16.  python library/clock_ring_probe.py wave_invert_s2 wave_invert_field_s2"""
import os, sys, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import port as PT, lib, compose as CP, fieldpart as FP
torch.set_num_threads(1)
_plain = PT.Strip
def ld(n): return FP.load(n) if lib.meta(n).get('field') else lib.load(n)
for name in sys.argv[1:]:
    p = ld(name); row = []
    for m in (0.5, 1.0, 2.0, 3.0):
        amps = []
        for c in range(5):
            rng = np.random.default_rng(100 + c + int(1000 * m))
            if m == 1.0 and c == 0 and not isinstance(p, FP.FieldPart): PT.Strip = _plain
            else: PT.Strip = lambda slots, loop=False: FP.CloudStrip(slots, m, rng, loop=loop)
            r = CP.Ring(p, 7); PT.Strip = _plain
            ys = np.array([float(r.step()[0]) for _ in range(1500)]); late = ys[1000:]; zc = np.where(np.diff(np.sign(late)) > 0)[0]; per = np.mean(np.diff(zc)) if len(zc) > 2 else 0; amps.append((np.abs(late).max(), per))
        row.append(f'{m:g}x ' + ' '.join(f'{a:.2f}/{q:.0f}' for a, q in amps))
    print(name, ' | '.join(row), flush=True)
