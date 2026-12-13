"""Fill the pillbug body card's cost table from measurements on the body, not from a person.

    python pillbug/measure-card.py motor    # runs pillbug/cost-probe.mjs, writes autobrain/bodies/pillbug_motor.body.json

The card keeps everything else from autobrain/bodies/pillbug.body.json (whose costs were typed from ENERGY and
match the flat-bill measurement exactly). Raw measurement: pillbug/results/costs-<model>-20261213.json.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
model = sys.argv[1] if len(sys.argv) > 1 else "motor"
raw = subprocess.run(["node", "pillbug/cost-probe.mjs", model], cwd=ROOT, check=True, capture_output=True, text=True).stdout
m = json.loads(raw)
(ROOT/f"pillbug/results/costs-{model}-20261213.json").write_text(raw, encoding="utf-8", newline="\n")
card = json.loads((ROOT/"autobrain/bodies/pillbug.body.json").read_text(encoding="utf-8"))
card["name"] = f"pillbug_{model}"
card["source"] += f" Costs measured by pillbug/cost-probe.mjs under the '{model}' energy bill (9 trips per number)."
card["numbers"]["costs"].update(
    walk_per_m=m["walk_smooth"]["per_m"], roll_per_m=m["roll_smooth"]["per_m"],
    roll_extra_per_m={"rough ground": round(m["roll_rough"]["per_m"] - m["roll_smooth"]["per_m"], 4)},
    curl_once=m["roll_smooth"]["curl"], measured=True)
(ROOT/f"autobrain/bodies/pillbug_{model}.body.json").write_text(json.dumps(card, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(card["numbers"]["costs"], indent=1))
