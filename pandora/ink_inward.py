"""Portable Ink Critters growth and offline replay."""
import json
from pathlib import Path
import subprocess
from mendel.ink_inward import write, emit

ROOT = Path(__file__).resolve().parents[1]


def grow(request, out):
    path = Path(out)
    path.mkdir(parents=True, exist_ok=False)
    (path/"request.json").write_text(json.dumps(dict(operation="pandora/ink_inward.py", request=request)))
    (path/"inward_genome.js").write_bytes(emit(write()).encode())
    return verify(path)


def verify(folder):
    data = (Path(folder)/"inward_genome.js").read_bytes()
    if data != emit(write()).encode():
        raise ValueError("Genome mismatch")
    return json.loads(subprocess.check_output(["node","pandora/ink_inward.mjs"],
                                               cwd=ROOT, input=data))
