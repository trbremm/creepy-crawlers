"""Run fixed-eye motion comparisons with the same optics as flight."""
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory() as work:
    packet = Path(work) / "packet"
    subprocess.run([sys.executable, "../benchmark.py", "prepare", packet], check=True)
    with (packet / "arena.cjs").open("a") as f:
        f.write("\nmodule.exports = {isPulse};\n")
    subprocess.run(["node", "direction.cjs", packet], check=True)
