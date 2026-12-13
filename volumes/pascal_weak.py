"""Separate weak pulse shape from weak drive at row 12."""
import json
from pathlib import Path

from .pascal_fresh import evaluate, inputs, one_relay, quiet_chain, report


def run():
    source = Path(__file__).with_name("results") / "pascal_fresh32.json"
    previous = json.loads(source.read_text())
    runner = one_relay()
    quiet = quiet_chain(runner, 32)
    raw = inputs(runner, 1/64)
    targets = {"natural": raw["none"]["gain"], "restored": previous["0.5"]["target"]}
    return {key: evaluate(runner, quiet, raw, target) for key, target in targets.items()}


if __name__ == "__main__":
    report(run())
