"""The ribbon kernel: the older ribbon parts (bug/vol.Ribbon) as strip exports.

The vision parts (bearing_s*, steer_s*; runtime library/vision.py:Seer) are not DenseStrips.
Their points are rows of 16 learned positions per slice, their inputs drive the points directly
through trained gains (gin), and their read-out has a constant (c):

    h <- (1 - ALPHA) h + ALPHA tanh(A h + W h + gin . x + bias)      out = ro . h + c

The strip runtime (volumes/portable.py, volumes/native/field_board.cpp) runs this with two
additions that leave every other export unchanged: a cell point that has a write (fin >= 0, fu)
adds u . x to its drive on the same tick, and a readout constant `rc`. So a ribbon export is a
strip export with no field slices: `inputs` are the ports that drive points, `layout` is two
groups (sl 0 = the points the output reads, sl 1 = the rest) and `ribbon` records the true
slices and how the part was assembled. W, gin, ro, c, bias and A are the float32 values the
Seer computes, written as doubles; the reference replay runs bug/vol.Ribbon in float64 on them.

Two assemblies, as the Seer wires them (library/vision.py):
  steer_s*    2 slices, both fed the same arrow (m_x, m_y); the output is slice 1, channel 0 (dip).
  bearing_s*  a ring of N = 12 slices, one brightness (dip) per slice, run with its mirror image
              (a second ring fed x[-s]); the output is the arrow m = (2/N) sum_j o_j (cos ph_j, sin ph_j)
              with o_j the mean of ring j and mirror -j. The arrow is folded into the readout.

    python -m volumes.strip export steer_s2       (dispatches here)
"""
import hashlib
import math
import os
import sys

from .engine import require
from .strip import PARTS, ROOT, probe_inputs

SEER = "library/vision.py:Seer"
EYE_N = 12


def meta(pid):
    import json
    path = PARTS/f"{pid}.json"
    return json.loads(path.read_bytes()) if path.is_file() else {}


def is_ribbon(pid):
    return meta(pid).get("runtime") == SEER


def plan(pid):
    """The strip-style plan of a ribbon part, or raise with the reason."""
    m = meta(pid)
    require(m.get("runtime") == SEER, f"{pid}: not a ribbon part")
    if m.get("job") == "steer":
        return dict(layout=["P", "P"], out_slices=[0], output="dip64", inputs=["arrow64"], assembly="pair, shared arrow")
    require(m.get("job") == "bearing", f"{pid}: unknown ribbon job {m.get('job')!r}")
    return dict(layout=["P", "P"], out_slices=[0], output="arrow64", inputs=["dip64"]*EYE_N,
                assembly=f"ring of {EYE_N}, mirror-paired")


def _vol():
    os.environ.setdefault("D", "1")
    os.environ.setdefault("AXIS", "1")
    for sub in ("library", "bug"):
        path = str(ROOT/sub)
        if path not in sys.path:
            sys.path.insert(0, path)
    import lib
    import vol
    return lib, vol


def _ribbons(pid):
    """The Ribbons the Seer builds for this part (float32, as the Seer runs them)."""
    lib, V = _vol()
    p = lib.load(pid)
    job = meta(pid)["job"]
    if job == "steer":
        return V, [V.Ribbon([p], [0, 0])]
    return V, [V.Ribbon([p], [0]*EYE_N, loop=True), V.Ribbon([p], [0]*EYE_N, loop=True)]


def export(pid, density=1):
    import torch
    require(density == 1, "Ribbon parts have learned point places: they export at density 1 only")
    job = meta(pid)["job"]
    pl = plan(pid)
    V, rbs = _ribbons(pid)
    K = V.K
    n = sum(r.S*K for r in rbs)
    W, sl_true, fin, fu, rd, A, base = [], [], [], [], [], [], []
    rc = [0., 0.]
    offset = 0
    for ring, r in enumerate(rbs):
        S = r.S
        i, j = r.W.nonzero(as_tuple=True)
        W += [(int(a)+offset, int(b)+offset, float(r.W[a, b])) for a, b in zip(i.tolist(), j.tolist())]
        for k in range(S*K):
            s = k // K
            sl_true.append(s + ring*S)
            A.append(float(r.A[k]))
            base.append(float(r.bias[k]))
            g = r.gin[k].tolist()
            ro = float(r.ro[k, 0])
            if job == "steer":
                fin.append(0)
                fu.append([float(g[0]), float(g[1])])
                rd.append([ro, 0.] if s == S-1 else [0., 0.])
            else:
                N = S
                src = s if ring == 0 else (-s) % N            # the mirror ring hears x[-s]
                j_out = s if ring == 0 else (-s) % N          # ... and its slice s stands for output -s
                ph = 2*math.pi*j_out/N
                fin.append(src)
                fu.append([float(g[0]), 0.])
                rd.append([ro*math.cos(ph)/N, ro*math.sin(ph)/N])
        offset += S*K
    if job == "steer":
        rc = [float(rbs[0].c[-1, 0]), 0.]
    else:
        N = rbs[0].S
        c = float(rbs[0].c[0, 0])
        rc = [math.fsum(2*c*math.cos(2*math.pi*j/N)/N for j in range(N)),
              math.fsum(2*c*math.sin(2*math.pi*j/N)/N for j in range(N))]
    sl = [0 if (x != 0. or y != 0.) else 1 for x, y in rd]
    weights = dict(n=n, isf=[False]*n, sl=sl, A=A, base=base,
                   W=dict(i=[a for a, _, _ in W], j=[b for _, b, _ in W], w=[w for _, _, w in W]),
                   fin=fin, fu=fu, rd=rd, rc=rc)
    spec = dict(kernel="strip", id=pid, density=1)
    source = PARTS/f"{pid}.pt"
    exported = dict(**spec, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    layout=pl["layout"], loop=False, links="summed",
                    placement="bug/vol.Ribbon (learned point places, no draw)",
                    inputs=pl["inputs"], out_slice=0, output=pl["output"], pair=None,
                    alpha=float(V.W2.ALPHA), weights=weights,
                    ribbon=dict(runtime=SEER, assembly=pl["assembly"], slices=sl_true,
                                note="sl 0 = points the output reads, sl 1 = the rest; true slices here"))
    return exported, dict(part=spec, cases=reference(pid, pl))


def reference(pid, pl):
    """Replay through bug/vol.Ribbon in float64 (the Seer's arithmetic, double precision)."""
    import torch
    V, rbs = _ribbons(pid)
    job = meta(pid)["job"]
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.float64)
    try:
        for r in rbs:
            for attr in ("W", "gin", "ro", "c", "bias", "A"):
                setattr(r, attr, getattr(r, attr).double())
        cases = []
        for name, rows in probe_inputs(pl["inputs"]):
            for r in rbs:
                r.reset(1)
            ticks = []
            for row in rows:
                vals = list(row.values())
                if job == "steer":
                    m = torch.tensor(vals[0], dtype=torch.float64)
                    out = float(rbs[0].step(m[None, None].expand(1, 2, 2))[0, -1, 0])
                else:
                    N = rbs[0].S
                    x = torch.tensor(vals, dtype=torch.float64)[None, :, None]
                    mi = (-torch.arange(N)) % N
                    o = 0.5*(rbs[0].step(x)[..., 0] + rbs[1].step(x[:, mi])[..., 0][:, mi])
                    ph = 2*math.pi*torch.arange(N, dtype=torch.float64)/N
                    out = [float((o*torch.cos(ph)).sum()*2/N), float((o*torch.sin(ph)).sum()*2/N)]
                ticks.append(dict(inputs=row, outputs=dict(out=out)))
            cases.append(dict(name=name, ticks=ticks))
        return cases
    finally:
        torch.set_default_dtype(old)
