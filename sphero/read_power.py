"""One battery reading, with no wake, locator reset, or motor request."""

import json
import sys

from .power import inspect_power


def read(address):
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT

    matches = [
        t
        for t in scanner.find_toys(toy_types=(BOLT,), timeout=9)
        if t.address.casefold() == address.casefold()
    ]
    if len(matches) != 1:
        raise ValueError("Robot unavailable")
    with matches[0] as toy:
        return inspect_power(toy)


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1]), allow_nan=False))
