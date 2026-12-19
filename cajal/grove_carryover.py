"""Generate locked, fresh worlds and run the original pressure evaluator."""
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pandora.kraken_grove import world, ROOT

data = ROOT / "kraken/results/grove-v1"


def panel(start):
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        (folder / "genomes.json").write_bytes((data / "genomes.json").read_bytes())
        worlds = [world(4, seed) for seed in range(start, start + 4)]
        (folder / "worlds.json").write_text(json.dumps(worlds))
        subprocess.run(["node", "cajal/grove.mjs", folder, "carryover"], cwd=ROOT, check=True)
        return json.loads((folder / "carryover.json").read_bytes())


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        rows = [r for part in pool.map(panel, (101, 105, 109)) for r in part]
    assert len(rows) == 24
    (data / "carryover.json").write_bytes((json.dumps(rows) + "\n").encode())
