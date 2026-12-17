"""Offline rhythm measurements for uniformly sampled tissue traces."""
from fractions import Fraction
from itertools import combinations
import numpy as np


def frequency(x):
    """Dominant non-DC line, cycles/tick. None for flat or unresolved traces."""
    x = np.asarray(x, float)
    if x.ndim != 1 or len(x) < 32 or not np.isfinite(x).all():
        raise ValueError("need at least 32 finite samples per trace")
    if np.ptp(x) < 1e-7:
        return None
    n = len(x)*8
    power = abs(np.fft.rfft((x-x.mean())*np.hanning(len(x)), n))
    # A pulse train can give many equally strong harmonics. Prefer the
    # lowest tied peak, without mistaking a shoulder for a separate line.
    peaks = (power >= np.r_[0., power[:-1]]) & (power > np.r_[power[1:], 0.])
    k = int(np.flatnonzero(peaks & (power >= .999*power.max()))[0])
    return k/n if k >= 24 else None


def phasors(x, freq, blocks=4):
    """One unit phasor per block. Weak projections count as zero."""
    x = np.asarray(x, float)
    size = x.shape[-1]//blocks
    t = np.arange(size)
    y = x[..., :size*blocks].reshape(*x.shape[:-1], blocks, size)
    y = y-y.mean(-1, keepdims=True)
    z = y @ (np.hanning(size)*np.exp(-2j*np.pi*freq*t))
    valid = abs(z) > np.maximum(1e-8, .05*size*y.std(-1))
    return np.divide(z, abs(z), out=np.zeros_like(z), where=valid)


def inspect(traces, tolerance=.02):
    """Named traces. Ratios refer to rates, never to amplitudes."""
    if len({len(v) for v in traces.values()}) != 1:
        raise ValueError("use aligned traces of equal length")
    rates = {k: frequency(v) for k, v in traces.items()}
    lines = {}
    for k, f in rates.items():
        x = np.asarray(traces[k], float)
        harmonics = []
        if f:
            w = (x-x.mean())*np.hanning(len(x))
            for h in range(1, 6):
                if h*f >= .5:
                    break
                harmonics.append(float(2*abs(w @ np.exp(-2j*np.pi*h*f*np.arange(len(x)))) /
                                       np.hanning(len(x)).sum()))
        lines[k] = dict(period=1/f if f else None, amplitudes=harmonics)
    links = []
    for a, b in combinations(traces, 2):
        if not rates[a] or not rates[b]:
            continue
        r = rates[b]/rates[a]
        ratio = Fraction(float(r)).limit_denominator(8)
        p, q = ratio.numerator, ratio.denominator
        if not p or p > 8 or abs(ratio/r-1) > tolerance:
            continue
        # Compare actual block phases at the candidate common rate.
        u = phasors(traces[a], rates[a])
        v = phasors(traces[b], rates[a]*p/q)
        links.append(dict(a=a, b=b, rate_b_over_a=f"{p}/{q}",
                          relative_error=float(abs(ratio/r-1)),
                          concentration=float(abs(np.mean(u**p * v.conj()**q)))))
    # Three simultaneous rate relations, not evidence for a three-way interaction.
    edges = {(e["a"], e["b"]): e for e in links}
    triples = []
    for trio in combinations(traces, 3):
        pairs = list(combinations(trio, 2))
        if all(pair in edges for pair in pairs):
            ab, ac, bc = [edges[pair] for pair in pairs]
            if Fraction(ab["rate_b_over_a"])*Fraction(bc["rate_b_over_a"]) == Fraction(ac["rate_b_over_a"]):
                triples.append(dict(channels=list(trio),
                                    weakest=min(edges[p]["concentration"] for p in pairs)))
    return dict(lines=lines, relations=links, triples=triples)
