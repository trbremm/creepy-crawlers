"""Freeze static predictions separately from executing any trial."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from .distinctions import forecast

EXAMPLES = Path(__file__).parent / "examples"


def design():
    draws = []
    for seed in (13, 37, 71):
        rng = Random(seed)
        draws += [f"{rng.randrange(-999999, 1000000)}/1000000" for _ in range(8)]
    smooth = json.loads((EXAMPLES/"smooth_memory.json").read_text())
    reference = json.loads((EXAMPLES.parent/"observers/smooth_observer.json").read_text())
    three = json.loads((EXAMPLES/"three_resting_states.json").read_text())
    yield "known", smooth, reference
    for name, gain, radius in [
            ("weak", "9/10", "1/40"), ("critical", 1, "1/40"),
            ("slow", "101/100", "1/40"), ("fast", "121/100", "1/40"),
            ("coarse", "101/100", "1/4")]:
        yield name, smooth, dict(reference, constants={"gain":gain}, radius=radius,
                                 starts=["1/10000", "-19/20", 0, *draws])
    yield "neutral", smooth, dict(reference, constants={"gain":1}, parameters={"brake":0},
                                  starts=[0,"-1/5","3/4"])
    for output in ("signed", "power"):
        yield output, three, dict(constants={}, pulse="kick", output=output, radius="1/40",
                                  starts=["2999/10000","3001/10000","-3001/10000","3/10",0,*draws])


def freeze():
    for name, desc, observer in design():
        report = forecast(desc, observer)
        print(name, report["restoring"], report["distinguishable"],
              [p["ticks"] for p in report["predictions"][:4]], flush=True)
        yield dict(name=name, descriptor=desc, observer=observer, report=report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    rows = list(freeze())
    blob = json.dumps(rows, indent=2, allow_nan=False).encode()
    with args.out.open("xb") as file:
        file.write(blob)
    print(sha256(blob).hexdigest())


if __name__ == "__main__":
    main()
