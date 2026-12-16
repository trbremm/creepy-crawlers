"""Separate an actuator's status from a pending reflex's slow relief signal."""

from datetime import datetime, timezone
from itertools import product
import json

import numpy as np

from reflex_beat_probe import (
    ANGLE_PER_TICK, HERE, TIMEOUT, VOLUMES, Hold, Reflex, exact_clock,
    measure, phase_clock, schedule,
)


ARMS = ("deadline", "confirmed_only", "confirmed_with_timeout")


class ConfirmationHold(Hold):
    def __init__(self, clock, enabled, delay, drop_first, allow_unknown_retry):
        super().__init__("beat", *clock)
        self.enabled = enabled
        self.delay = delay
        self.drop_first = drop_first
        self.allow_unknown_retry = allow_unknown_retry
        self.attempts = []
        self.pending_reports = {}
        self.reports = []
        self.accepted = None

    def issued(self, tick, action):
        super().issued(tick, action)
        self.accepted = None
        self.attempts.append(tick)
        if not (self.drop_first and len(self.attempts) == 1):
            self.pending_reports[tick + self.delay] = (tick, self.result_at(tick, action))
        else:
            self.reports.append(dict(issued=tick, status="dropped"))

    def result_at(self, tick, action):
        return self.enabled[tick]

    def open(self, tick, returned):
        report = self.pending_reports.pop(tick, None)
        if report is not None:
            issued, accepted = report
            stale = issued != self.pending
            self.reports.append(dict(tick=tick, issued=issued, accepted=accepted, stale=stale))
            if not stale:
                self.accepted = accepted
        if self.pending is None or returned:
            return super().open(tick, returned)
        can_retry = self.accepted is False or (self.accepted is None and self.allow_unknown_retry)
        if can_retry and self.reference is not None and self.valid[tick]:
            progress = -np.angle(self.arrows[tick] * self.reference.conjugate())
            if progress + 1e-12 >= TIMEOUT * ANGLE_PER_TICK:
                self.events.append(dict(tick=tick, reason="timeout", age=tick - self.pending,
                                        confirmed_block=self.accepted is False))
                self.pending = None
                return True
        return False


def episode(spec, clock, arm, case):
    delay, status_delay, blocked, drop_first, magnitude, sign = case
    natural = schedule(magnitude, sign, False, blocked)
    hold = (Hold("beat", *clock) if arm == "deadline" else
            ConfirmationHold(clock, natural[1], status_delay, drop_first, arm == "confirmed_with_timeout"))
    trace = Reflex(spec, "relief_switch", delay).run(*natural, hold=hold)
    return dict(arm=arm, relief_delay=delay, status_delay=status_delay, blocked=blocked,
                drop_first=drop_first, magnitude=magnitude, sign=sign, **measure(trace, sign),
                holds=hold.events, reports=getattr(hold, "reports", []), trace=trace)


def main():
    spec = json.loads((VOLUMES / "reflex_graph.json").read_text())
    clock = phase_clock(exact_clock(5, 0), exact_clock(6, 2))
    rows = [episode(spec, clock, arm, case)
            for case in product((3, 9), (1, 3, 9), (False, True), (False, True), (1, 2, 4), (-1, 1))
            for arm in ARMS]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = HERE / "results" / f"reflex_confirmation_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(timeout=TIMEOUT, rows=rows), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
