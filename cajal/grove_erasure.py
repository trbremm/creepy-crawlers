"""Replay timing forks and challenge any residual state."""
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
        subprocess.run(["node", "cajal/grove.mjs", folder, "erasure"], cwd=ROOT, check=True)
        return json.loads((folder / "erasure.json").read_bytes())


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        rows = [r for part in pool.map(panel, (201, 205, 209)) for r in part]
    assert len(rows) == 12
    prior = json.loads((data.parent / "wave-v1/timing.json").read_bytes())
    for new, old in zip(rows, prior, strict=True):
        assert new["seed"] == old["seed"]
        for a, b in zip(new["cases"], old["cases"], strict=True):
            for key in ("corrupt", "selection", "pair", "lesson"):
                assert a[key] == b[key]
            assert [r["held"] for r in a["pairs"]] == [
                b["later"]["distance"], b["later"]["fromSham"][0], b["later"]["fromSham"][2]]
    (data.parent / "wave-v1/erasure.json").write_bytes((json.dumps(rows) + "\n").encode())
