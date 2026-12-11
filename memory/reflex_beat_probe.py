"""Use a beat phase reference to time the pending action of the minimal reflex."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch

from beat_socket_probe import exact_clock
from beat_clock_probe import RELAYS, clock, join, lib


HERE = Path(__file__).resolve().parent
VOLUMES = HERE.parent / "volumes"
sys.path.insert(0, str(VOLUMES))
from reflex_probe import Reflex, schedule


CLOCK_START = 128
TIMEOUT = 6
ANGLE_PER_TICK = 2 * np.pi / 84


class Hold:
    """One pending attempt, released by relief or by the supplied clock."""

    def __init__(self, mode, arrows=None, valid=None):
        self.mode = mode
        self.arrows = arrows
        self.valid = valid
        self.pending = None
        self.reference = None
        self.events = []

    def open(self, tick, returned):
        if self.pending is None:
            return True
        age = tick - self.pending
        if returned:
            self.events.append(dict(tick=tick, age=age, reason="relief"))
            self.pending = None
            return True
        timed_out = False
        if self.mode == "timer":
            timed_out = age >= TIMEOUT
        elif self.mode == "beat" and self.reference is not None and self.valid[tick]:
            progress = -np.angle(self.arrows[tick] * self.reference.conjugate())
            timed_out = progress + 1e-12 >= TIMEOUT * ANGLE_PER_TICK
        if timed_out:
            self.events.append(dict(tick=tick, age=age, reason="timeout"))
            self.pending = None
            return True
        return False

    def issued(self, tick, action):
        self.pending = tick
        if self.mode == "beat":
            self.reference = self.arrows[tick] if self.valid[tick] else None


def phase_clock(a, b):
    window = slice(CLOCK_START, CLOCK_START + 120)
    return join(a, b)[window], ((np.abs(a) >= 0.10) & (np.abs(b) >= 0.10))[window]


def measure(trace, sign):
    attempts = [t for t, row in enumerate(trace) if row["action"]]
    realized = [t for t, row in enumerate(trace) if row["realized"]]
    ack = [t for t, row in enumerate(trace) if row["returned"]]
    return dict(attempts=attempts, realized=realized, relief=ack,
                opposite=sum(row["realized"] * sign < 0 for row in trace),
                duplicates_before_first_relief=sum(t < (ack[0] if ack else len(trace)) for t in realized) > 1)


@torch.no_grad()
def main():
    spec = json.loads((VOLUMES / "reflex_graph.json").read_text())
    exact = phase_clock(exact_clock(5, 0), exact_clock(6, 2))
    clocks = {("ungated", None): None, ("wait", None): None, ("timer", None): None, ("exact_beat", 2): exact}
    for name in RELAYS:
        p = lib.load(name)
        a = clock(p, 5, 1, 31, include_join=True)
        for offset in (0, 2):
            b = clock(p, 6, 1, 131, offset, include_join=True)
            clocks[(name, offset)] = phase_clock(a, b)

    rows = []
    for delay, blocked, magnitude, sign in product((1, 3, 6, 9), (False, True), (1, 2, 4), (-1, 1)):
        natural = schedule(magnitude, sign, False, blocked)
        loop = Reflex(spec, "relief_switch", delay)
        timer_trace = None
        for (arm, offset), samples in clocks.items():
            if arm == "ungated":
                hold = None
            elif samples is None:
                hold = Hold(arm)
            else:
                hold = Hold("beat", *samples)
            trace = loop.run(*natural, hold=hold)
            if arm == "timer":
                timer_trace = trace
            if arm == "exact_beat":
                assert trace == timer_trace
            rows.append(dict(arm=arm, offset=offset, delay=delay, blocked=blocked,
                             magnitude=magnitude, sign=sign, **measure(trace, sign),
                             release_events=hold.events if hold else [], trace=trace))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    dest = HERE / "results" / f"reflex_beat_{stamp}.json"
    with dest.open("x", encoding="utf-8") as file:
        json.dump(dict(timeout=TIMEOUT, rows=rows), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(dest, flush=True)


if __name__ == "__main__":
    main()
