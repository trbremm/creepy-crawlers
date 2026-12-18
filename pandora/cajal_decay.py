"""Reproduce the Kraken failure, then run isolated Cajal pupils on the recordings."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from .cajal_swim import observers, ROOT
from .kraken_routes import run


def study(folder):
    subprocess.run(["node", "cajal/decay.mjs", folder], check=True, cwd=ROOT,
                   input=json.dumps(observers([11, 29, 47])).encode())
    rows = [r for i in range(3) for r in json.loads((folder / f"trace{i}.json").read_bytes())]
    cases = [r for r in rows if r["bits"] == 3]
    assert len(cases) == 6 and len(rows) == 48
    summary = {}
    for key in cases[0]["trace"]["variants"]:
        summary[key] = dict(
            correct_sign=sum(r["trace"]["variants"][key]["drives"][6] * r["target"] > 0 for r in rows),
            held_of_six=sum(r["replay"][key]["first"] == r["target"] and
                            r["replay"][key]["held"] >= 25 for r in cases))
    summary["local"] = {
        str(cases[0]["local"][j]["lobes"]): sum(r["local"][j]["first"] == r["target"]
            and r["local"][j]["held"] >= 25 for r in cases) for j in range(13)}
    pupils = json.loads((folder / "pupils.json").read_bytes())
    summary["pupil_frozen_random"] = [sum(r["counts"][j] for r in pupils) for j in range(3)]
    for r in cases:
        for t in range(3):
            a, b = [r["replay"][k]["steps"][t] for k in ("original", "pair")]
            assert a["cortex"] == b["cortex"]
            assert (a["torque"] == b["torque"]) == (t < 2)
            for i in range(8):
                for j in range(8):
                    for layer in range(3):
                        assert (a["layers"][i][j][layer] != b["layers"][i][j][layer]) == (layer <= t)
    print(summary)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "genome.json").write_bytes((ROOT / "kraken/results/spectrum-v2/genome.json").read_bytes())
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i: run(folder, "autopsy", i), range(3)))
    study(folder)
