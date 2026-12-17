"""Readout control on copies. Run against sleep-0.json from dreamscape_sleep."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from .dreamscape_sleep import run, sleeper_boards


def study(source):
    states = json.loads(source.read_bytes())["states"]
    boards = sleeper_boards()
    cut = deepcopy(states)
    for prior in cut.values():
        memory = prior["memory"]
        trace = memory.get("survival", memory.get("resonance"))
        assert not trace["history"]
        del trace["summary"]
    rows = {}
    for mode, copies in (("intact", states), ("cut", cut)):
        rows[mode] = run(boards, states=copies, seed=201217, index=0)["stats"]
    for name in boards:
        a, b = [rows[mode][name].pop("commands") for mode in rows]
        rows["cut"][name]["changed"] = sum(x != y for x, y in zip(a, b, strict=True))
    return rows


if __name__ == "__main__":
    print(json.dumps(study(Path(sys.argv[1])), indent=2))
