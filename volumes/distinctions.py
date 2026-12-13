"""Static analysis for monotone one-register polynomial schedules.

Optional analysis dependencies are isolated from the portable compiler.
"""
from functools import lru_cache

from .engine import Compiler, scalar


def check(ok, reason):
    if not ok:
        raise ValueError("distinctions: " + reason)


def extract(program, pulse, constants, output):
    """Symbolically fold the schedule twice, once cutting at the register."""
    import sympy as sp
    x, u = sp.symbols("x u", real=True)
    ins = program["inputs"]
    check(pulse in ins and set(constants) == set(ins)-{pulse}, "bind every other input")
    check(all(t == "scalar" for _, t in ins.values()), "scalar inputs only")
    check(output in program["outputs"], "unknown observation port")
    delayed = [(s, d, init) for _, _, args in program["steps"] for s, d, init in args if d]
    check(len({s for s, _, _ in delayed}) == 1 and
          all(d == 1 and s >= 0 and scalar(init) == 0 for s, d, init in delayed),
          "need a single one-tick state initially zero")
    register = delayed[0][0]
    values = {slot: u if key == pulse else sp.Rational(str(scalar(constants[key])))
              for key, (slot, _) in ins.items()}
    for dest, op, args in program["steps"]:
        check(op in ("add", "mul", "copy", "half"), "unsupported operation " + op)
        operands = [sp.Rational(init) if s < 0 else x if d else values[s] for s, d, init in args]
        a = operands[0]
        if op == "copy":
            v = a
        elif op == "half":
            v = -a
        else:
            v = a + operands[1] if op == "add" else a * operands[1]
        values[dest] = sp.expand(v)
        check(sp.Poly(values[dest], x, u).total_degree() <= 12, "degree above 12")
    check(register not in [s for s, _ in ins.values()], "state must be computed")
    transition = values[register]
    check(sp.expand(transition.subs(x, 0)-u) == 0, "pulse must initialize state directly")
    f = transition.subs(u, 0)
    # Output must depend on current state only. Substitute the current state
    # through the pulse, then check the identity for every old state and pulse.
    y = values[program["outputs"][output][0]]
    read = y.subs(x, 0).subs(u, x)
    check(sp.expand(y-read.subs(x, transition)) == 0, "output depends on other history")
    return x, f, read


def real_roots(expr, x):
    import sympy as sp
    if not expr.has(x):
        return []
    p = sp.Poly(expr, x)
    if p.degree() == 1:
        return [-p.nth(0)/p.nth(1)]
    try:
        return list(dict.fromkeys(p.real_roots()))
    except NotImplementedError as exc:
        raise ValueError("unsupported algebraic readout boundary") from exc


def extrema(expr, x):
    return [expr.subs(x, z) for z in [-1, 1, *[r for r in real_roots(expr.diff(x), x)
                                               if -1 < r < 1]]]


def clock(drift, x, start, end, slope_floor):
    """Enclose first passage using a spatial mesh, independent of tick count.

    In the direction of motion v > 0. For a step from a to a+v(a),
    if m <= v' <= M throughout that step then integral(1/v) across it
    lies between 1/h(M) and 1/h(m), h(d)=d/log1p(d). Bound the slopes
    across every possible step touching each cell. See DISTINCTIONS.md.
    """
    import numpy as np
    import sympy as sp
    sign = 1 if end > start else -1
    a, b = sign*start, sign*end
    poly = sp.Poly(sign*drift.subs(x, sign*x), x)
    coeff = np.array([float(c) for c in poly.all_coeffs()])
    # A geometric mesh at both ends handles starts near a separator.
    z = np.linspace(-36, 36, 65537)
    edges = np.unique(np.r_[a, a+(b-a)/(1+np.exp(-z)), b].clip(a, b))
    width = np.diff(edges)
    mid = edges[:-1]+width/2
    speed = np.polyval(coeff, mid)
    slope = np.polyder(coeff)
    # Outward numerical padding. These are engineering estimates, not
    # interval-arithmetic certificates. Fail closed near cancellation.
    error = 32*np.finfo(float).eps*np.polyval(abs(coeff), abs(mid))
    bound = np.polyval(abs(slope), np.maximum(abs(edges[1:]), abs(edges[:-1])))
    radius = bound*width/2 + error
    check(len(mid) and np.all(speed > radius), "insufficient precision for passage time")
    # Earliest start of an intersecting step from the monotone image grid.
    image = edges + np.polyval(coeff, edges)
    j = np.maximum(0, np.searchsorted(image, edges[:-1], side="left")-1)
    left, right = edges[j], image[1:]
    center = (left+right)/2
    curvature = np.polyval(abs(np.polyder(slope)), np.maximum(abs(left), abs(right)))
    slack = curvature*(right-left)/2 + 1e-13
    derivative = np.polyval(slope, center)

    def h(d):
        return np.divide(d, np.log1p(d), out=np.ones_like(d), where=d != 0)

    lower = np.sum(width*h(np.maximum(slope_floor-1, derivative-slack))/(speed+radius))
    upper = np.sum(width*h(derivative+slack)/(speed-radius))
    check(np.isfinite(upper) and upper < 1e12, "passage too slow to resolve")
    return [max(1, int(np.ceil(lower-1e-8))), int(np.floor(upper+1e-8))+1]


class Analysis:
    """The pulse domain is [-1,1]. Stable means attracting from both sides in-domain."""

    def __init__(self, descriptor, spec):
        import sympy as sp
        program = Compiler(descriptor).build(spec.get("parameters"), prune_dead=True)
        self.program = program
        x, f, read = extract(program, spec["pulse"], spec["constants"], spec["output"])
        self.x, self.drift, self.read = x, sp.expand(f-x), read
        self.eps = sp.Rational(str(scalar(spec["radius"])))
        check(self.eps > 0, "positive observation radius required")
        self.floor = min(extrema(f.diff(x), x))
        check(self.floor > 0 and f.subs(x, -1) >= -1 and f.subs(x, 1) <= 1,
              "cannot prove an increasing self-map on [-1,1]")
        self.roots = [r for r in real_roots(self.drift, x) if -1 <= r <= 1]
        self.turns = real_roots(read.diff(x), x)
        self.stable = []
        self.equilibria = []
        for i, r in enumerate(self.roots):
            lo = self.roots[i-1] if i else -1
            hi = self.roots[i+1] if i+1 < len(self.roots) else 1
            attracts = ((r == -1 or self.drift.subs(x, (lo+r)/2) > 0) and
                        (r == 1 or self.drift.subs(x, (hi+r)/2) < 0))
            if attracts:
                self.stable.append(r)
            self.equilibria.append(dict(state=str(r), reading=str(read.subs(x, r)),
                                        restoring=bool(attracts), slope=str(f.diff(x).subs(x, r))))

    def summary(self):
        # Maximum number of disjoint closed output bands, sorted by right edge.
        selected = []
        for y in sorted(self.read.subs(self.x, r) for r in self.stable):
            if not selected or y-selected[-1] > 2*self.eps:
                selected.append(y)
        return dict(map=str(self.drift+self.x), readout=str(self.read), radius=str(self.eps),
                    fixed="continuum" if self.drift == 0 else self.equilibria,
                    restoring=len(self.stable), distinguishable=len(selected),
                    separated_readings=list(map(str, selected)))

    @lru_cache(maxsize=256)
    def boundary(self, root, direction):
        y = self.read.subs(self.x, root)
        levels = [y-self.eps, y+self.eps]
        crossings = [v for level in levels for v in real_roots(self.read-level, self.x)
                     if direction*(v-root) > 0 and -1 <= v <= 1]
        return min(crossings, key=lambda v: abs(v-root))

    def predict(self, pulse):
        import sympy as sp
        s = sp.Rational(str(scalar(pulse)))
        check(-1 <= s <= 1, "pulse outside [-1,1]")
        x = self.x
        delta = self.drift.subs(x, s)
        if delta == 0:
            root = s
        elif delta > 0:
            root = next(r for r in self.roots if r > s)
        else:
            root = next(r for r in reversed(self.roots) if r < s)
        y = self.read.subs(x, root)
        row = dict(pulse=str(s), limit=float(root), reading=float(y), restoring=root in self.stable)
        if not row["restoring"]:
            return dict(row, ticks=None, reason="no restoring destination")
        check(not any(min(s, root) < r < max(s, root) for r in self.turns),
              "readout may reverse during approach")
        if abs(self.read.subs(x, s)-y) <= self.eps:
            return dict(row, ticks=[0, 0])
        end = self.boundary(root, 1 if s > root else -1)
        return dict(row, ticks=clock(self.drift, x, float(s), float(end), float(self.floor)))


    def separation(self, pulse, gap):
        """First lasting output gap for opposite pulses in a symmetric circuit."""
        import sympy as sp
        x = self.x
        size = abs(sp.Rational(str(scalar(pulse))))
        threshold = sp.Rational(str(scalar(gap)))
        check(0 <= size <= 1 and threshold > 0, "invalid pulse or gap")
        check(sp.expand(self.drift.subs(x, -x)+self.drift) == 0,
              "opposite-pulse timing needs odd feedback")
        distance = sp.expand(self.read - self.read.subs(x, -x))
        if distance.subs(x, 1) < 0:
            distance = -distance
        check(not any(0 < r < 1 for r in real_roots(distance.diff(x), x)),
              "output gap may reverse")
        result = dict(magnitude=str(size), minimum_gap=str(threshold), ticks=None)
        delta = self.drift.subs(x, size)
        if delta == 0:
            limit = size
        elif delta > 0:
            limit = next(r for r in self.roots if r > size)
        else:
            limit = next(r for r in reversed(self.roots) if r < size)
        final = distance.subs(x, limit)
        result["final_gap"] = float(final)
        if final < threshold:
            return dict(result, reason="no lasting separation at this resolution")
        if distance.subs(x, size) >= threshold:
            return dict(result, ticks=[0, 0])
        if final == threshold:
            return dict(result, reason="approaches the gap only in the limit")
        end = next(r for r in real_roots(distance-threshold, x) if size < r < limit)
        return dict(result, ticks=clock(self.drift, x, float(size), float(end), float(self.floor)))


def forecast(descriptor, spec):
    analysis = Analysis(descriptor, spec)
    result = dict(**analysis.summary(), predictions=[analysis.predict(p) for p in spec["starts"]])
    if "opposite_pairs" in spec:
        result["opposite_pairs"] = [analysis.separation(p, spec["minimum_gap"])
                                    for p in spec["opposite_pairs"]]
    return result
