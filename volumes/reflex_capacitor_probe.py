"""Test whether a bounded charge store can replace the existing signed reflex trace."""

from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import random
import sys

from engine import Compiler, Runner
from reflex_probe import HORIZON, Reflex, schedule


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "memory"))
from reflex_beat_probe import Hold, exact_clock, phase_clock


def build_charge_trace(spec, passive):
    """Wrap the existing capacitor in a signed zero point and selectable feedback socket."""
    descriptor = json.loads((HERE / "examples" / "capacitor.json").read_text())
    descriptor["entry"] = "signed_trace"
    limit = spec["clip"]
    retain = Fraction(3, 4) if passive else Fraction(1)
    active = retain if passive else Fraction(spec["small_signal_gain_numerators"]["relief_switch"], spec["gain_denominator"])
    quiet = Fraction(spec["quiet_gain_numerator"], spec["gain_denominator"])
    return Compiler(descriptor).build({
        "capacity": 2 * limit, "center": limit, "retain": str(retain),
        "active_feedback": str(active - retain), "quiet_feedback": str(quiet - retain),
    })


def fresh_step(program):
    runner = Runner.from_program(program)
    gate, signal = (program["inputs"][key][0] for key in ("armed", "signal"))

    def step(armed, value):
        signed, = runner.step(((gate, armed), (signal, value)), encode_output=False)
        return signed

    return step


def evaluate(spec, programs, clock, arm, delay, inputs, pending):
    stimulus, enabled = inputs
    hold = Hold("beat", *clock) if pending else None
    step = fresh_step(programs[arm]) if arm != "stock" else None
    return Reflex(spec, "relief_switch", delay).run(stimulus, enabled, hold=hold, trace_step=step)


def intent_fixture(kind, seed, sign):
    magnitude = 3 + Fraction(random.Random(seed).choice((-1, 0, 1)), 8)
    ticks = {"compact": (0, 1, 2, 3), "sparse": (0, 12, 24, 36),
             "single": (0,), "blocked": (0,)}[kind]
    pulse = Fraction(8) if kind == "blocked" else magnitude
    signal = [sign * pulse if t in ticks else 0 for t in range(HORIZON)]
    enabled = [kind != "blocked" or t >= 40 for t in range(HORIZON)]
    return signal, enabled


def metrics(trace, sign):
    correct = [i for i, row in enumerate(trace) if row["realized"] * sign > 0]
    wrong = sum(row["realized"] * sign < 0 for row in trace)
    return {
        "first": correct[0] if correct else None,
        "realized": len(correct),
        "repeats": max(0, len(correct) - 1),
        "opposites": wrong,
        "blocked": sum(bool(r["action"]) and not r["enabled"] for r in trace),
    }


def main():
    spec = json.loads((HERE / "reflex_graph.json").read_text())
    programs = {"compatible": build_charge_trace(spec, False), "passive": build_charge_trace(spec, True)}
    clock = phase_clock(exact_clock(5, 0), exact_clock(6, 2))
    compatibility = []
    for delay, sign, magnitude, repeat, blocked, pending in product(
            (1, 3, 9), (-1, 1), (1, 2, 4, 8), (False, True), (False, True), (False, True)):
        inputs = schedule(magnitude, sign, repeat, blocked)
        baseline = evaluate(spec, programs, clock, "stock", delay, inputs, pending)
        trial = evaluate(spec, programs, clock, "compatible", delay, inputs, pending)
        assert trial == baseline, (delay, sign, magnitude, repeat, blocked, pending)
        compatibility.append(dict(delay=delay, sign=sign, magnitude=magnitude, repeat=repeat, initially_blocked=blocked,
                                  pending=pending, ticks=len(baseline), **metrics(trial, sign)))
    comparisons = []
    for kind, seed, sign, delay in product(("compact", "sparse", "single", "blocked"),
                                           (11, 29, 47), (-1, 1), (1, 3, 9)):
        inputs = intent_fixture(kind, seed, sign)
        for arm in ("stock", "compatible", "passive"):
            trace = evaluate(spec, programs, clock, arm, delay, inputs, True)
            comparisons.append(dict(kind=kind, seed=seed, sign=sign, delay=delay, arm=arm,
                                    **metrics(trace, sign), trace=trace))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"reflex_capacitor_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump({"compatibility": compatibility, "fixture_comparisons": comparisons,
                   "programs": programs}, file, separators=(",", ":"), allow_nan=False, default=str)
        file.write("\n")
    print(f"{len(compatibility)} paired traces match exactly ({len(compatibility) * HORIZON} ticks)")
    for kind in ("compact", "sparse", "single", "blocked"):
        for arm in ("stock", "compatible", "passive"):
            rows = [r for r in comparisons if r["kind"] == kind and r["arm"] == arm]
            with_act = [r["first"] for r in rows if r["first"] is not None]
            print(kind, arm, len(with_act), "/", len(rows),
                  "first ticks", (min(with_act), max(with_act)) if with_act else (),
                  "repeats", sum(r["repeats"] for r in rows), "opposite", sum(r["opposites"] for r in rows))
    print(path)


if __name__ == "__main__":
    main()
