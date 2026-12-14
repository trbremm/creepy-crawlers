"""Run python -m shadow_turn from the repository root with Node 22."""
import json
from pathlib import Path
import subprocess

from babel.steering import board, trials


def main():
    variants = trials()
    boards = {key: board(variants[key])["payload"]["cases"] for key in ("cold", "adapted")}
    result = subprocess.check_output(
        ["node", Path(__file__).with_name("experiment.mjs")],
        input=json.dumps(boards), text=True)
    print(json.dumps(json.loads(result), indent=2))


if __name__ == "__main__":
    main()
