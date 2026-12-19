"""Reconstruct selected world 105 and run the held-feedback comparison."""
import json
import subprocess
import tempfile
from pathlib import Path
from pandora.kraken_grove import world, ROOT

data = ROOT / "kraken/results/grove-v1"
if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        (folder / "genomes.json").write_bytes((data / "genomes.json").read_bytes())
        (folder / "worlds.json").write_text(json.dumps([world(4, 105)]))
        subprocess.run(["node", "cajal/grove.mjs", folder, "feedback"], cwd=ROOT, check=True)
        (data / "feedback.json").write_bytes((folder / "feedback.json").read_bytes())
