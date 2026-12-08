"""Hand-rule check of the bug's design before any training (nothing here is a part; it picks the teacher rules).
Wave: invert chain, LAG 1 tick per segment, tick = one physics step (DT 0.02). Legs: reflex rule. Steer s in [-1, 1] (s > 0 = turn left)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'walk'))
import milli as M, crawl as C

def teacher(y, a, h, s, side, spd=0.7, k=2.0, rev=1.5, mode='amp'):
    """y: wave at the leg's segment (left legs; right legs get -y = antiphase); a swing angle, h lift; side +1 left, -1 right.
    lift target: down when the leg's wave > 0. swing: forward while lifted, back while down, centred by -k a.
    steer 'amp': the inner side's stroke shrinks and reverses (amplitude 1 - rev*max(0, side*s))."""
    yy = y * side
    lift = np.clip((np.where(yy > 0, 0.0, 1.0) - h) / (C.VH * C.DT), -1, 1)
    up = (h > 0.4).astype(float)
    amp = 1 - rev * np.maximum(0, side * s) if mode == 'amp' else np.ones_like(yy)
    sw = np.clip(spd * amp * (2 * up - 1) - k * a, -1, 1)
    return sw, lift

def run(ns, P, s=0.0, steps=500, mode='amp', bend=0.0, spd=0.7, k=2.0, rev=1.5, seed=0):
    e = M.Millipede(ns); e.reset(seed); side = e.side; sg = e.sg
    for t in range(steps):
        y = np.array([(-1) ** i * np.sin(2 * np.pi * (t - (i + 1)) / P) for i in range(ns)])
        sw, lift = teacher(y[sg], e.a, e.h, s, side, spd, k, rev, mode)
        bt = np.full(ns - 1, bend * s * M.BMAX)
        *_, info = e.step(np.stack([sw, lift], 1), np.clip((bt - e.b) / (M.VB * M.DT), -1, 1))
    return info['x'], info['y'], info['heading'], info['belly']

if __name__ == '__main__':
    for ns in (3, 4, 6):
        for P in (16, 20, 24, 32):
            x, y, th, b = run(ns, P); print(f'ns {ns} P {P}: x {x:6.2f} y {y:5.2f} heading {th:5.2f}')
    for mode, bend in (('amp', 0.0), ('none', 1.0), ('amp', 1.0)):
        for s in (-1, -0.5, 0, 0.5, 1):
            x, y, th, b = run(4, 24, s, mode=mode, bend=bend); print(f'{mode} bend {bend} s {s:+.1f}: dist {np.hypot(x,y):6.2f} heading {th:6.2f} rad in 10 s')
