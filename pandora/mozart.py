"""Paired shelf-ring experiment. Only the volume and field joins run online."""
import numpy as np
import torch

from library import fieldpart
from mozart import frequency, phasors

PART = "wave_invert_field_s2"
WINDOW = 512


def strip(n, seed, density):
    part = fieldpart.load(PART)
    return fieldpart.CloudStrip([None]+[part]*n, density, np.random.default_rng(seed),
                                sigma=.05, loop=True)


def warm(ring, n):
    # Same finite birth input as library.compose.Ring. Then only re-entry.
    h = ring.zeros(1)
    f = torch.zeros(1, 1, 2)
    snapshots = []
    for t in range(WINDOW+13):
        if t < n+1:
            f[0, 0, 0] = np.sin(np.pi*t/(n+1))
        else:
            f = out[:, -1:]
        h, out = ring.step(h, f)
        if t >= WINDOW and (t-WINDOW) % 4 == 0:
            snapshots.append(h.clone())
    return torch.cat(snapshots)


@torch.no_grad()
def run(seed, n, gain=.25, density=1.):
    a, b = strip(7, seed, density), strip(n, seed+1000, density)
    ha = warm(a, 7)
    hb = warm(b, n)[:1].repeat(8, 1)
    aa, ab = a.arrows(ha), b.arrows(hb)
    tape = torch.empty(3*WINDOW, 20)
    for t in range(len(tape)):
        fa, fb = aa[:, -1:], ab[:, -1:].clone()
        if WINDOW <= t < 2*WINDOW:
            fb[:4] += gain*fa
        ha, aa = a.step(ha, fa)
        hb, ab = b.step(hb, fb)
        tape[t] = torch.cat((aa[:, 0, 0], ab[:, 0, 0], ab[:, (n+1)//2, 0]))
    return tape.numpy().T.astype(float)


def assay(tape, inside=True):
    a = tape[:4]
    b, cut = np.split(tape[12:] if inside else tape[4:12], 2)
    np.testing.assert_array_equal(b[:, :WINDOW], cut[:, :WINDOW])
    np.testing.assert_array_equal(cut, np.repeat(cut[:1], 4, axis=0))
    f = frequency(a[0, :WINDOW])
    periods = []
    for trace in (a, cut, b):
        periods.append([1/r if (r := frequency(w)) else None
                        for w in np.split(trace[0], 3)])
    scores = {}
    for name, x in [("open", b), ("closed", cut)]:
        scores[name] = []
        for j in (1, 2):
            sl = slice(j*WINDOW, (j+1)*WINDOW)
            if not f:
                scores[name].append(0.)
                continue
            u, v = phasors(a[:, sl], f), phasors(x[:, sl], f)
            scores[name].append(float(abs((u*v.conj()).mean())))
    # Can the final free receiver still resolve the four sender histories?
    # Remove common drift by comparing across starts in the last block only.
    g = frequency(b[0, -WINDOW:])
    memory = 0.
    if f and g:
        label = phasors(a[:, WINDOW:2*WINDOW], f)[:, -1]
        late = phasors(b[:, -WINDOW:], g)[:, -1]
        memory = float(abs((label*late.conj()).mean()))
    # A weak line at the forced frequency can be coherent even when it loses
    # to another oscillation. Check every start, not only the printed example.
    def matches(x):
        rates = [frequency(y) for w in np.split(x, 3, axis=1) for y in w]
        return [bool(f and r and abs(r/f-1) <= .03) for r in rates]
    dominant = np.array(matches(b)).reshape(3, 4).sum(1).tolist()
    return dict(periods=periods, scores=scores, late_label=memory, dominant=dominant)
