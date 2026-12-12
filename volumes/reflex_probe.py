"""Compile a minimal signed reflex loop and measure its gain and relief dynamics."""

import argparse
from datetime import datetime, timezone
from fractions import Fraction
from graphlib import TopologicalSorter
from itertools import product
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from bump_bayes import dot


HERE = Path(__file__).resolve().parent
HORIZON = 120


class Reflex:
    def __init__(self, spec, arm, delay):
        if type(delay) is not int or delay < 1:
            raise ValueError("A realized action must return after at least one tick")
        if spec["gain_denominator"] <= 0 or not 0 < spec["threshold"] <= spec["clip"]:
            raise ValueError("Invalid trace scale")
        self.denominator = spec["gain_denominator"]
        self.growth_num = spec["small_signal_gain_numerators"][arm]
        self.quiet_num = spec["quiet_gain_numerator"]
        self.threshold = spec["threshold"]
        self.clip = spec["clip"]
        self.amplitude = spec["actuation"]
        self.relief = arm in spec["relief_edges"]
        self.flip = spec["seam_half_turns"] % 2 == 1
        self.switching = arm == spec["gain_switch"]
        self.delay = delay

    def run(self, stimuli, enabled, hold=None, *, trace_step=None):
        x = Fraction(0)
        armed = True
        rows = []
        for tick, (u, active) in enumerate(zip(stimuli, enabled, strict=True)):
            realized_before = rows[tick - self.delay]["realized"] if tick >= self.delay else 0
            returned = (-realized_before if self.flip else realized_before) if self.relief else 0
            if self.switching and returned:
                armed = False
            elif u:
                armed = True
            gain = Fraction(self.growth_num if armed else self.quiet_num, self.denominator)
            if trace_step is None:
                x = max(Fraction(-self.clip), min(Fraction(self.clip), gain * x + u + returned))
            else:
                x = trace_step(armed, u + returned)
            action = self.amplitude if x >= self.threshold else -self.amplitude if x <= -self.threshold else 0
            if hold is not None:
                if not hold.open(tick, returned):
                    action = 0
                if action:
                    hold.issued(tick, action)
            rows.append(dict(stimulus=u, enabled=active, trace=str(x), armed=armed, gain=str(gain),
                             action=action, realized=action if active else 0, returned=returned))
        return rows

    def lean_config(self):
        flag = lambda x: str(x).lower()
        return (f"⟨{self.growth_num}, {self.quiet_num}, {self.denominator}, {self.threshold},"
                f" {self.clip}, {self.amplitude}, {flag(self.relief)}, {flag(self.flip)},"
                f" {flag(self.switching)}, {self.delay}⟩")


def schedule(magnitude, sign, repeat, blocked, horizon=HORIZON):
    stimuli = [sign * magnitude if t == 0 or (repeat and t == 70) else 0 for t in range(horizon)]
    enabled = [not blocked or t >= 40 for t in range(horizon)]
    return stimuli, enabled


def measure(rows):
    before_next = rows[:70]
    first = next((t for t, r in enumerate(rows) if r["action"]), None)
    relief = next((t for t, r in enumerate(rows) if r["returned"]), None)
    return dict(first_action=first, first_relief=relief,
                actions=sum(r["action"] != 0 for r in rows),
                first_episode_realized=sum(r["realized"] != 0 for r in before_next),
                first_episode_opposite=sum(r["realized"] * rows[0]["stimulus"] < 0
                                           for r in before_next),
                realized=sum(r["realized"] != 0 for r in rows),
                blocked_attempts=sum(r["action"] != 0 and not r["enabled"] for r in rows))


def lean_checks(spec, lean):
    checks = []
    for arm, delay, blocked in product(spec["small_signal_gain_numerators"], (1, 3), (False, True)):
        loop = Reflex(spec, arm, delay)
        stimuli, enabled = schedule(4, -1 if blocked else 1, False, blocked, 48)
        stdout = loop.run(stimuli, enabled)
        pairs = ", ".join(f"({u}, {str(b).lower()})" for u, b in zip(stimuli, enabled))
        expected = ", ".join(f"({int(Fraction(row['trace']) * loop.denominator ** i)}, "
                             f"{row['action']}, {row['realized']}, {str(row['armed']).lower()})"
                             for i, row in enumerate(stdout, 1))
        checks.append(f"example : Reflex.run {loop.lean_config()} [{pairs}] = [{expected}] := by native_decide")
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    with TemporaryDirectory() as temp:
        path = Path(temp) / "CompiledReflex.lean"
        path.write_text((HERE / "Reflex.lean").read_text() + "\nset_option maxRecDepth 8192\n"
                        + "\n".join(checks) + "\n", encoding="utf-8")
        subprocess.run([lean, "--root=" + temp, str(path)], cwd=temp, check=True)
    return dict(version=version, checked_traces=len(checks), checked_ticks_per_trace=48)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    args = parser.parse_args()
    spec = json.loads((HERE / "reflex_graph.json").read_text())
    tuple(TopologicalSorter(spec["tick_graph"]).static_order())
    lean = lean_checks(spec, args.lean)
    print(f"Lean checked {lean['checked_traces']} compiled traces", flush=True)

    rows = []
    gains = []
    for arm, delay in product(spec["small_signal_gain_numerators"], (1, 3)):
        loop = Reflex(spec, arm, delay)
        for enabled in ([True] * 5, [False] * 5):
            positive, negative = (loop.run([u, 0, 0, 0, 0], enabled) for u in (1, -1))
            contrast = [(Fraction(a["trace"]) - Fraction(b["trace"])) / 2
                        for a, b in zip(positive, negative)]
            gains.append(dict(arm=arm, delay=delay, enabled=enabled[0],
                              measured=[str(b / a) for a, b in zip(contrast, contrast[1:])]))
        for repeat, magnitude, blocked in product((False, True), (0, 1, 2, 4), (False, True)):
            traces = {}
            for sign in (-1, 1):
                trace = loop.run(*schedule(magnitude, sign, repeat, blocked))
                if not magnitude:
                    assert all(Fraction(r["trace"]) == 0 and not r["action"] for r in trace)
                traces[sign] = trace
                rows.append(dict(arm=arm, delay=delay, repeat=repeat, magnitude=magnitude,
                                 blocked=blocked, sign=sign, **measure(trace), trace=trace))
            for neg, pos in zip(traces[-1], traces[1]):
                assert Fraction(neg["trace"]) == -Fraction(pos["trace"])
                assert all(neg[k] == -pos[k] for k in ("action", "realized", "returned"))
                assert neg["armed"] == pos["armed"]

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    dest = HERE / "results" / f"fundamental_reflex_{stamp}.json"
    with dest.open("x", encoding="utf-8") as file:
        json.dump(dict(graph=spec, lean=lean, horizon=HORIZON, gains=gains, rows=rows),
                  file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    with dest.with_suffix(".dot").open("x", encoding="utf-8") as file:
        file.write(dot(spec["tick_graph"]))
    print(dest, flush=True)


if __name__ == "__main__":
    main()
