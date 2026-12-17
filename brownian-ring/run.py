"""Materialize only the pinned Turing runtime in a temporary directory."""
from pathlib import Path
import subprocess
import sys
import tempfile

REV = "4abcd1d04ebd161763e380df8bcd74bc9053013b"
out = Path(sys.argv[1]).resolve()
out.mkdir()
with tempfile.TemporaryDirectory() as tmp:
    for name in ("brain.js", "reader.js", "frozen.js", "super.cjs", "memory.cjs"):
        data = subprocess.check_output(["git", "show", f"{REV}:playground/highlife/{name}"])
        (Path(tmp) / name).write_bytes(data)
    subprocess.run(["node", str(Path(__file__).with_name("probe.cjs").resolve()),
                    tmp, str(out)], check=True)
