"""BOLT ambient-light profile for the standard observation and pulse host."""

import math
import sys

from . import hardware


def reading(raw):
    group = raw.get("ambient_light")
    value = group.get("ambient_light") if isinstance(group, dict) else None
    if type(value) in (float, int) and math.isfinite(value) and value >= 0:
        return value
    return None


def main():
    if sys.argv[1:2] not in (["observe"], ["pulse"]):
        raise SystemExit("Use observe or pulse with the standard hardware options.")
    # Scope the extra SDK group to this CLI invocation. Preserve the frozen
    # T1 and Knock Twice host and their original sensor masks.
    previous = hardware.SENSORS
    try:
        hardware.SENSORS = (*previous, "ambient_light")
        hardware.main()
    finally:
        hardware.SENSORS = previous


if __name__ == "__main__":
    main()
