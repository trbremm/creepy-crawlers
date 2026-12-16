"""Run python -m steer_rescue from the project root. Node 22+, no hardware."""
import json
from pathlib import Path
import subprocess

from babel.steering import board, trials
from volumes.relations import RAILS, table


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions for the replay")
    variants = trials()
    cold, spare = variants["cold"], variants["adapted"]
    assert cold[1] == spare[1] and cold[0] == "Z" and spare[0] == "I"
    downstream = {key: table([cold[0], [key, cold[1][1]]]) for key in RAILS}
    assert set(downstream.values()) == {(0, 0), (1, 1)}
    wrong = ["Z", ["I", cold[1][1]]]
    compiled = {k: board(tree)["payload"]["cases"] for k, tree in
                [("cold", cold), ("spare", spare), ("wrong", wrong)]}
    result = subprocess.check_output(
        ["node", Path(__file__).with_name("twin.mjs")],
        input=json.dumps(compiled), text=True)
    print(json.dumps(dict(downstream=downstream, runs=json.loads(result)), indent=2))


if __name__ == "__main__":
    main()
