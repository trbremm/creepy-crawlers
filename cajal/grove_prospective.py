"""Generate locked, fresh worlds and run the original pressure evaluator."""
import json
import sys
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pandora.kraken_grove import world, ROOT

data = ROOT / "kraken/results/grove-v1"


def panel(start, immediate=False, mode='normal'):
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        (folder / "genomes.json").write_bytes((data / "genomes.json").read_bytes())
        worlds = [world(4, seed) for seed in range(start, start + 8)]
        (folder / "worlds.json").write_text(json.dumps(worlds))
        subprocess.run(["node", "cajal/grove.mjs", folder, "prospective", "immediate" if immediate else "delayed",
                        mode], cwd=ROOT, check=True)
        return json.loads((folder / "prospective.json").read_bytes())


if __name__ == "__main__":
    repeat = "--repeat" in sys.argv
    opposition = "--opposition" in sys.argv or repeat
    mode = "first" if repeat and "--first" in sys.argv else "opposition" if opposition else "normal"
    direct = "--direct" in sys.argv or opposition
    starts = (601, 609, 617) if repeat else (501, 509, 517) if opposition else (401, 409, 417) if direct else (301, 309, 317)
    with ThreadPoolExecutor(3) as pool:
        rows = [r for part in pool.map(panel, starts, [False]*3, [mode]*3) for r in part]
        if direct:
            early = [r for part in pool.map(panel, starts, [True]*3, [mode]*3) for r in part]
            for a, b in zip(rows, early, strict=True):
                assert a["seed"] == b["seed"]
                if "cases" in a:
                    assert (a["first"], a["relay"], a["cue"]) == (b["first"], b["relay"], b["cue"])
                    a["immediate"] = b["cases"]
    assert len(rows) == 24
    (data.parent / "wave-v1" / ("repeat-first.json" if mode == "first" else "repeat-strong.json" if repeat else "opposition.json" if opposition else "direct.json" if direct else "prospective.json")).write_bytes((json.dumps(rows) + "\n").encode())
