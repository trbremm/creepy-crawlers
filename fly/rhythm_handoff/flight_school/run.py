"""Prepare unmodified API fixtures plus an isolated vertical disturbance fixture."""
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
    (packet/"fresh.json").write_text(json.dumps(benchmark.cases(263777)), encoding="utf8")
    src = (packet/"flight.cjs").read_text(encoding="utf8")
    for before, after in [
        ("new Fly([0, 0, ALTITUDE]", "new Fly([0, 0, ALTITUDE + fixture.offset]"),
        ("return {pass, safe,", "return {finalHeight:fly.p[2],pass, safe,")
    ]:
        assert src.count(before)==1
        src = src.replace(before,after)
    (packet/"offset.cjs").write_text(src,encoding="utf8")
    arms = sys.argv[1:] or ["fixed","live","prior","steer","vertical","edges","restart"]
    for arm in arms:
        subprocess.run(["node", HERE/"check.cjs", packet, arm], check=True, cwd=HERE)
