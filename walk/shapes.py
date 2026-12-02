"""Body shapes for the segmented crawler (milli.Millipede.set_shape). Each shape is a dict of per-segment arrays:
seg_len (segment length, default 0.8), width (body width, 0.6), leg_len (1.0), legs (True = the segment has a leg pair).
family(name, ns) gives named, hand-made shapes (used only for testing); random_shape(rng, ns) gives the training shapes."""
import numpy as np

FAMILIES = ('uniform', 'taper', 'taper_rev', 'long_legs', 'short_legs', 'long_seg', 'short_seg', 'head', 'abdomen', 'gaps', 'beetle')


def family(name, ns):
    u = np.linspace(0, 1, ns); L, W, LL, legs = np.full(ns, 0.8), np.full(ns, 0.6), np.full(ns, 1.0), np.ones(ns, bool)
    if name == 'taper': LL = 1.4 - 0.8 * u; W = 0.9 - 0.6 * u                  # big front, small rear
    elif name == 'taper_rev': LL = 0.6 + 0.8 * u; W = 0.3 + 0.6 * u            # small front, big rear
    elif name == 'long_legs': LL = np.full(ns, 1.6)
    elif name == 'short_legs': LL = np.full(ns, 0.6)
    elif name == 'long_seg': L = np.full(ns, 1.2)
    elif name == 'short_seg': L = np.full(ns, 0.5)
    elif name == 'head': legs[:2] = False; W[:2] = 0.9                       # a legless head of 2 segments
    elif name == 'abdomen': k = max(1, round(0.3 * ns)); legs[-k:] = False; W[-k:] = 1.0; L[-k:] = 1.0   # legless rear third
    elif name == 'gaps': legs[2::3] = False                                   # every third segment legless
    elif name == 'beetle': L = np.where(u < 0.5, 0.6, 1.0); W = np.where(u < 0.5, 0.6, 1.2); LL = np.where(u < 0.5, 1.3, 1.0); legs = u < 0.6
    else: assert name == 'uniform', name
    return dict(seg_len=L, width=W, leg_len=LL, legs=legs)


def random_shape(rng, ns, p_legless=0.2):
    """Smoothly varying random body: segment length 0.5-1.2, width 0.3-1.0, leg length 0.6-1.5 (a random linear trend
    plus per-segment jitter), and each segment legless with probability p_legless (at least 3 leg pairs kept)."""
    u = np.linspace(-1, 1, ns)
    def prof(lo, hi):
        m = rng.uniform(lo, hi); s = rng.uniform(-1, 1) * (hi - lo) / 3
        return np.clip(m + s * u + rng.normal(0, (hi - lo) / 10, ns), lo, hi)
    legs = rng.random(ns) >= p_legless
    while legs.sum() < 3: legs[rng.integers(ns)] = True
    return dict(seg_len=prof(0.5, 1.2), width=prof(0.3, 1.0), leg_len=prof(0.6, 1.5), legs=legs)
