"""Grow a portable, fixed Quill controller and replay its offline controls."""
import json
from pathlib import Path
import subprocess

from mendel.quill import genome, emit

ROOT = Path(__file__).resolve().parents[1]


def grow(request, out):
    path = Path(out)
    path.mkdir(parents=True, exist_ok=False)
    (path/"request.json").write_text(json.dumps(dict(operation="pandora/ink_critters.py",
                                                    request=request)), encoding="utf8")
    (path/"quill_genome.js").write_text(emit(genome()), encoding="utf8", newline="\n")
    return verify(path)


def verify(folder):
    genome_file = (Path(folder)/"quill_genome.js").resolve()
    if genome_file.read_bytes() != emit(genome()).encode():
        raise ValueError("Quill genome changed")
    return json.loads(subprocess.check_output(
        ["node", "pandora/ink_critters.mjs"], cwd=ROOT, input=genome_file.read_bytes()))
