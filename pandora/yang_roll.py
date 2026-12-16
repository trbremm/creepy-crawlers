"""One supervised SPRK+ exploration. No motor commands without --arm."""
import argparse
from datetime import datetime
from types import SimpleNamespace

from sphero import hardware as hw
from sphero.curious_t1 import Gate, GAIN, PAIR_LIMIT as LIMIT
from .yang import HOME, BODY, session, load


class RollGate(Gate):
    motor_limit = LIMIT
    speed_limit = None


def explore(toy, trace, *, connection=None, live=lambda:True, limit=LIMIT, seconds=1.8, report=None, link=None, atlas=False):
    gate = RollGate()
    gate.motor_limit = hw.roll_limit(limit)
    if seconds is None:
        gate.gap_limit = gate.deadline = gate.distance_limit = float("inf")
    else:
        gate.deadline = seconds + .7
    args = SimpleNamespace(mode="controller", heading_zero=0., gain=GAIN, roll_cap=gate.motor_limit, seconds=gate.deadline+2.3)
    if atlas:
        from .partner_live import yang_session as start_session, source
        memory = lambda: load(source("yang"))["checksum"]
    else:
        start_session = session
        memory = lambda: load(HOME/"memory.json")["checksum"]
    with start_session(toy.address, link=link) as sense:
        latest = None

        def observe(row):
            nonlocal latest
            if "brain_t" in row:
                # The sample is restored before logging and before the host gate.
                physical = row["sample"]
                row["sample"] = dict(physical,t=row["brain_t"])
                try:
                    latest = sense(row)
                finally:
                    row["sample"] = physical
            else:
                latest = sense(row)
            return latest

        def allow(sample, frame):
            args.roll_cap = gate.motor_limit = hw.roll_limit(limit)
            if not live():
                gate.halt = "cancelled"
            command = gate.apply(sample, frame, latest)
            if atlas and not latest["thump"]["ready"] and not gate.halt:
                command.update(speed=0,gate="calibrating")
            return command

        hw.emit(trace, dict(event="session", format=1, mode="controller", model="Sphero SPRK+",
                            name=BODY, controller="Yang Atlas + thump" if atlas else "Yang", gain=GAIN, motor_limit=gate.motor_limit,
                            parent=memory()))
        hw.run_body(connection or hw.connected(toy), args, trace, allow, observe_sample=observe,
                    continuous=live if seconds is None else None,
                    report=report, finished=lambda:gate.halt is not None and (seconds is None or gate.halt=="cancelled"))
    hw.emit(trace, dict(event="finished", checkpoint=memory()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", action="store_true", required=True)
    parser.parse_args()
    from spherov2 import scanner
    from spherov2.toy.sprk2 import Sprk2
    address = load(HOME/"memory.json")["body"]
    matches = [t for t in scanner.find_toys(toy_types=(Sprk2,))
               if t.address == address and t.name == BODY]
    if len(matches) != 1:
        raise RuntimeError("Yang unavailable")
    path = HOME / datetime.now().strftime("roll-%Y%m%d-%H%M%S.jsonl")
    print(path, flush=True)
    with path.open("x", encoding="utf-8") as trace:
        explore(matches[0], trace)


if __name__ == "__main__":
    main()
