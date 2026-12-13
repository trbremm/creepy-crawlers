"""Lowering helpers: capability-plan lines -> wiring-file nodes (layer 3 -> 4 of the description ladder,
volumes/PLAN_ir.md; the IR thread owns the sheet and plan formats, this module only emits board nodes).

Today it emits the named scaffolds a plan line may ask for, as exact geometry ops, so a scaffold becomes
a declared board node instead of Python in the body:
    delay(nodes, src, k, name)             src k ticks late (zeros before)
    moving_mean(nodes, src, n, name)       mean of the last n values of a dip, current one included
    demodulator(...)                       water/twowant.py's carrier demodulator for one joint
Every helper writes into `nodes` (a module's node dict) and returns the name of its output node.
Ops used: times, over (hand rules), dip_x, plus, x_of, scale_dip, shift_dip, clip_dip (geometry).
"""
from fractions import Fraction


def _lit(x):
    return {"value": str(Fraction(x).limit_denominator(10**9))}


def ident(nodes, src, name, delay=0):
    """a dip passed through (scale 1), optionally read `delay` ticks late"""
    link = src if not delay else {"from": src, "delay": delay}
    nodes[name] = {"op": "scale_dip", "inputs": [link, _lit(1)]}
    return f"{name}.out"


def delay(nodes, src, k, name):
    """src k ticks late; a module input (@x) is first passed through a node, since delays read node outputs"""
    if src.startswith("@"):
        src = ident(nodes, src, f"{name}_in")
    return ident(nodes, src, name, delay=k)


def moving_mean(nodes, src, n, name):
    """(x(t) + x(t-1) + ... + x(t-n+1)) / n, history zero before the first tick (water/twowant.py Mean)"""
    if src.startswith("@"):
        src = ident(nodes, src, f"{name}_in")
    acc = None
    for d in range(n):
        a = f"{name}_a{d}"
        nodes[a] = {"op": "dip_x", "inputs": [src if not d else {"from": src, "delay": d}]}
        if acc is None:
            acc = f"{a}.out"
        else:
            nodes[f"{name}_s{d}"] = {"op": "plus", "inputs": [acc, f"{a}.out"]}
            acc = f"{name}_s{d}.out"
    nodes[f"{name}_x"] = {"op": "x_of", "inputs": [acc]}
    nodes[name] = {"op": "scale_dip", "inputs": [f"{name}_x.out", _lit(Fraction(1, n))]}
    return f"{name}.out"


def clamp(nodes, src, lo, hi, name):
    """src clamped to [lo, hi] (shift to centre, clip, shift back)"""
    mid, half = (Fraction(lo) + Fraction(hi))/2, (Fraction(hi) - Fraction(lo))/2
    nodes[f"{name}_c"] = {"op": "shift_dip", "inputs": [src, _lit(-mid)]}
    nodes[f"{name}_k"] = {"op": "clip_dip", "inputs": [f"{name}_c.out", _lit(half)]}
    nodes[name] = {"op": "shift_dip", "inputs": [f"{name}_k.out", _lit(mid)]}
    return f"{name}.out"


def demodulator(nodes, cord, ref, period, quarter, gain, name, floor=Fraction(1, 1000),
                lo=-1.5, hi=1.5):
    """One want riding a carrier: mean(cord * ref) / (gain * max(mean(ref * ref), floor)), clamped.
    ref is the carrier copy at this joint, already delayed for the quadrature want (quarter ticks)."""
    r = delay(nodes, ref, quarter, f"{name}_ref") if quarter else ref
    if r.startswith("@"):
        r = ident(nodes, r, f"{name}_ref")
    nodes[f"{name}_p"] = {"op": "times", "inputs": [cord, r]}
    nodes[f"{name}_q"] = {"op": "times", "inputs": [r, r]}
    mp = moving_mean(nodes, f"{name}_p.out", period, f"{name}_mp")
    mq = moving_mean(nodes, f"{name}_q.out", period, f"{name}_mq")
    nodes[f"{name}_o"] = {"op": "over", "inputs": [mp, mq, _lit(floor)]}
    nodes[f"{name}_g"] = {"op": "scale_dip", "inputs": [f"{name}_o.out", _lit(1/Fraction(gain))]}
    return clamp(nodes, f"{name}_g.out", lo, hi, name)
