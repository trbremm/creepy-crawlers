"""Passive transport diagnostic. Results cannot unlock a motor stage."""

import argparse
import json
from queue import Queue
from pathlib import Path
import time

from . import knock as k
from pandora import workbench, needs
from sphero.operation import identity


def measure(interval):
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT

    with needs.database() as db:
        body = db.execute("SELECT body FROM body_names WHERE nickname='T1'").fetchone()[
            0
        ]
        seq = next(i for i, key, _, _ in workbench.runs(db) if key == body)
    _, session, _ = workbench.recording(seq)
    k.require(
        identity(session) == body and session["model"] == "Sphero BOLT", "Wrong body"
    )
    found = [
        t
        for t in scanner.find_toys(toy_types=(BOLT,))
        if t.address.casefold() == session["address"].casefold()
    ]
    k.require(len(found) == 1, "T1 unavailable")
    packets = Queue()

    def receive(packet):
        packets.put((time.monotonic(), packet))

    stamps = []
    with k.hw.connected(found[0]) as toy:
        power = k.inspect_power(toy)
        k.require(power["allowed"], "Need OK battery off charger")
        sensors = toy.sensor_control
        sensors.add_sensor_data_listener(receive)
        try:
            sensors.set_interval(interval)
            sensors.enable(*k.hw.SENSORS, "gyroscope")
            deadline = time.monotonic() + 7
            while time.monotonic() < deadline:
                stamp, raw = k.hw.take(packets, 0.5)
                k.translate(raw, [0, 0], "hungry")
                stamps.append(stamp)
                if stamp - stamps[0] >= 5:
                    break
        finally:
            sensors.remove_sensor_data_listener(receive)
            sensors.disable(*k.hw.SENSORS, "gyroscope")
    result = dict(
        request_ms=interval,
        body=body,
        power=power,
        stamps=stamps,
        stats=k.timing(stamps),
    )
    path = Path(__file__).parent / "results" / f"knock-cadence-{time.time_ns()}.json"
    with path.open("x") as stream:
        json.dump(result, stream, allow_nan=False)
    print(path, result["stats"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("interval", type=int, choices=(15, 20))
    measure(parser.parse_args().interval)
