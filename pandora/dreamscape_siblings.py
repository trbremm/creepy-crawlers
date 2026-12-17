"""Compare two equally old copies of Resonance with different recent lives."""
import json
from pathlib import Path
import sys
from mendel import dreamscape
from .dreamscape_sleep import run


def study(source):
    name = "aster_resonance"
    prior = json.loads(source.read_bytes())["states"][name]
    parent = dreamscape.grow(dreamscape.write(name))
    sleeper = dreamscape.grow_sleeper(dreamscape.sleep_card(name))
    return run({name: parent}, prior=prior, sleeper=sleeper, siblings=True)


if __name__ == "__main__":
    print(json.dumps(study(Path(sys.argv[1])), indent=2))
