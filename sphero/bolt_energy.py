"""Read BOLT power capabilities or integrate battery-side electrical telemetry."""

import argparse
import json
import math
from pathlib import Path
import time


def number(value, name):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def estimate_energy(samples, max_gap_s, idle_watts=None):
    """Trapezoidally integrate signed supply power where both endpoints are known."""
    if number(max_gap_s, "maximum gap") <= 0:
        raise ValueError("maximum gap must be positive")
    if idle_watts is not None and number(idle_watts, "idle power") < 0:
        raise ValueError("idle power must be nonnegative")

    first = previous = None
    covered = drawn = 0.0
    count = 0
    for sample in samples:
        t = number(sample["t"], "timestamp")
        volts = sample.get("battery_v")
        amps = sample.get("battery_a")
        power = None
        if volts is not None and number(volts, "battery voltage") <= 0:
            raise ValueError("battery voltage must be positive")
        if amps is not None:
            number(amps, "battery current")
        if volts is not None and amps is not None:
            power = volts * amps
        if previous is None:
            first = t
        else:
            previous_t, previous_power = previous
            dt = t - previous_t
            if dt <= 0:
                raise ValueError("timestamps must strictly increase")
            if dt <= max_gap_s and power is not None and previous_power is not None:
                drawn += (previous_power + power) * 0.5 * dt
                covered += dt
                count += 1
        previous = t, power
    duration = 0.0 if previous is None else previous[0] - first
    return {
        "supply_joules": drawn if count else None,
        "incremental_joules": drawn - idle_watts * covered if count and idle_watts is not None else None,
        "covered_seconds": covered,
        "unmeasured_seconds": max(0.0, duration - covered),
        "integrated_intervals": count,
    }


def power_capabilities(toy, power, reading_type, amplifiers):
    """Query Power CIDs before requesting readings absent from the BOLT wrapper."""
    commands = set(toy.get_supported_cids(19))
    result = {"power_cids": sorted(commands), "readings": {}}
    started = time.monotonic()
    getters = (
        (16, "battery_percent", lambda: power.get_battery_percentage(toy)),
        (37, "battery_v", lambda: power.get_battery_voltage_in_volts(toy, reading_type)),
        (39, "left_amplifier_a", lambda: power.get_current_sense_amplifier_current(toy, amplifiers.LEFT_MOTOR)),
        (39, "right_amplifier_a", lambda: power.get_current_sense_amplifier_current(toy, amplifiers.RIGHT_MOTOR)),
    )
    for cid, name, read in getters:
        if cid not in commands:
            result["readings"][name] = {"status": "unadvertised"}
        else:
            before = time.monotonic()
            try:
                value = number(read(), name)
            except Exception as error:
                result["readings"][name] = {"status": "unavailable", "reason": type(error).__name__}
            else:
                result["readings"][name] = {
                    "status": "read", "value": value,
                    "start_s": before - started, "end_s": time.monotonic() - started,
                }
    return result


def probe(address):
    from spherov2 import scanner
    from spherov2.commands.power import AmplifierIds, BatteryVoltageReadingTypes, Power
    from spherov2.toy.bolt import BOLT

    toys = scanner.find_toys(toy_types=(BOLT,))
    matches = [toy for toy in toys if toy.address.casefold() == address.casefold()]
    if len(matches) != 1:
        raise ValueError("Expected one BOLT with that address. Use hardware.py scan.")
    with matches[0] as toy:
        toy.wake()
        return power_capabilities(toy, Power, BatteryVoltageReadingTypes.CALIBRATED_AND_FILTERED, AmplifierIds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    hardware = modes.add_parser("probe", help="read electrical capabilities from a BOLT")
    hardware.add_argument("--address", required=True)
    replay = modes.add_parser("integrate", help="integrate timestamped battery-side voltage and current")
    replay.add_argument("trace", type=Path, help="JSONL records with t in seconds, battery_v and battery_a")
    replay.add_argument("--max-gap", required=True, type=float, help="longest trusted interval in seconds")
    replay.add_argument("--idle-watts", type=float, help="matched awake idle power for incremental cost")
    args = parser.parse_args()
    try:
        if args.mode == "probe":
            result = probe(args.address)
        else:
            with args.trace.open(encoding="utf-8-sig") as file:
                result = estimate_energy((json.loads(line) for line in file if line.strip()), args.max_gap, args.idle_watts)
    except (ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
