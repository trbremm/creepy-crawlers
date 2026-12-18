"""Run the insulated pressure bench using a validated Voice mesh."""
import argparse
import json
from pathlib import Path
import subprocess

from mendel import voice


def run(mobility=.18, swelling=.32):
    mesh = voice.grow(voice.write("spark"))["voice"]
    data = json.dumps(dict(mesh=mesh, mobility=mobility, swelling=swelling), allow_nan=False)
    return json.loads(subprocess.check_output(
        ["node", str(Path(__file__).with_suffix(".mjs"))], input=data.encode()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mobility", type=float, default=.18)
    p.add_argument("--swelling", type=float, default=.32)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    result = run(args.mobility, args.swelling)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Change in distal peak versus an idle neighbour (%)")
        print("delay    near     far   shifted   clamped  no-tension")
        for r in result["sweep"]:
            print(f'{r["delay"]:5}', *(f'{r[k]:8.3f}' for k in ("near","far","shifted","clamped","positiveOnly")))
        print("Peak with no local pulse", result["silent"])
