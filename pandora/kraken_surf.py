"""Grow a pressure forecast field. Keep the synthetic lessons in Cajal."""
import json
from pathlib import Path
import subprocess
import sys
from .kraken_routes import ROOT, run


def grow(folder):
    folder.mkdir(parents=True, exist_ok=False)
    genome = json.loads((ROOT / "kraken/results/skin-v1/genome.json").read_bytes())
    assert genome["version"] == 16
    genome["version"] = 17
    (folder / "genome.json").write_text(json.dumps(genome, indent=2) + "\n")
    subprocess.run(["node", "cajal/grove_surf.mjs", folder], check=True, cwd=ROOT)


def ring(folder):
    folder.mkdir(parents=True, exist_ok=False)
    genome = json.loads((ROOT / "kraken/results/surf-v1/genome.json").read_bytes())
    assert genome["version"] == 17
    genome["version"] = 18
    (folder / "genome.json").write_text(json.dumps(genome, indent=2) + "\n")
    subprocess.run(["node", "cajal/grove_ring.mjs", folder], check=True, cwd=ROOT)
    for index in range(3):
        run(folder, "surfBody", index)


def texture(folder):
    folder.mkdir(parents=True, exist_ok=False)
    genome = json.loads((ROOT / "kraken/results/surf-v2/genome.json").read_bytes())
    assert genome["version"] == 18
    genome["version"] = 19
    (folder / "genome.json").write_text(json.dumps(genome, indent=2) + "\n")
    subprocess.run(["node", "cajal/grove_texture.mjs", folder], check=True, cwd=ROOT)
    subprocess.run(["node", "cajal/grove_stream.mjs", folder], check=True, cwd=ROOT)


def pooled(folder, version=20):
    folder.mkdir(parents=True, exist_ok=False)
    genome = json.loads((ROOT / f"kraken/results/surf-v{version-17}/genome.json").read_bytes())
    assert genome["version"] == version-1
    genome["version"] = version
    (folder / "genome.json").write_text(json.dumps(genome, indent=2) + "\n")
    for args in ([], ["--linear"]):
        subprocess.run(["node", "cajal/grove_stream.mjs", folder, *args], check=True, cwd=ROOT)
    if version == 21:
        run(folder, "surfaceSchool", 1)
        for i in range(3):
            run(folder, "surfaceWake", i)
            run(folder, "surfaceMatch", i)


if __name__ == "__main__":
    build = pooled if "--pooled" in sys.argv else texture if "--texture" in sys.argv else ring if "--ring" in sys.argv else grow
    folder = Path(sys.argv[1]).resolve()
    if "--balanced" in sys.argv:
        pooled(folder, 21)
    else:
        build(folder)
