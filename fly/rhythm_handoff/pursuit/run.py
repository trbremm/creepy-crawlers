"""Prepare a fresh official packet. Run python fly/rhythm_handoff/pursuit/run.py."""
from pathlib import Path
import tempfile
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import benchmark

with tempfile.TemporaryDirectory() as work:
    packet = Path(work)/"packet"
    benchmark.prepare(packet)
    with (packet/"arena.cjs").open("a", encoding="utf8") as f:
        f.write("\nmodule.exports={evaluate,isPulse};\n")
    (packet/"fresh.json").write_text(json.dumps(benchmark.cases(170447)), encoding="utf8")
    arms = sys.argv[1:] or ["live", "hand", "cut", "seed29", "seed47"]
    subprocess.run(["node", HERE/"live.cjs", packet, *arms], check=True, cwd=HERE)
