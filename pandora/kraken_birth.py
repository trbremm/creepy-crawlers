"""Offline intake for the free mantle. No planner or behaviour supplier."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
GOAL = """The kraken is lame...I wanted an extended version of our tentacles
Mechanically speaking
I wanted those tentacles connected to a moving body
And with just a brain with senses and needs like hunger, energy conservation, curiosity, defensiveness, etc"""
NEEDS = {
    "hunger": "gut deficit",
    "energy conservation": "reserve deficit and motor work",
    "curiosity": "local sensory prediction error and exploration drive",
    "defensiveness": "local pressure and looming",
}


def birth():
    result = subprocess.run(
        ["node", "-e", "const m=require('./mendel/kraken_colony.cjs');"
         "console.log(JSON.stringify(m.read(m.founder).nodes))"],
        cwd=ROOT, check=True, capture_output=True, text=True)
    return dict(version=1, goal=GOAL, senses=NEEDS, source="genome_colonies seed 11",
                open=["useful preferences", "self-reported missing capability", "foraging"],
                nodes=json.loads(result.stdout))


if __name__ == "__main__":
    (ROOT / "docs/kraken/birth.json").write_text(
        json.dumps(birth(), separators=(",", ":")) + "\n", encoding="utf-8")
