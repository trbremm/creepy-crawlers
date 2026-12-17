"""Free swimmer experiment. A specific forecast test, no action planning."""
import json
from pathlib import Path
import subprocess
from .kraken_birth import ROOT, NEEDS


def run(*args):
    return json.loads(subprocess.check_output(["node", *args], cwd=ROOT, timeout=600))


def design(goal):
    return {"operation": "pandora/kraken_forecast.py", "request": goal, "needs": NEEDS,
            "test": "Forecast next joint angles on four swims. Compare hold and extrapolation.",
            "open": ["useful choices", "foraging", "gap signalling", "general intelligence"]}


def founder():
    return run("-e", "console.log(JSON.stringify(require('./mendel/kraken_forecast.cjs').genome))")


def save(folder, key, value):
    (folder / (key + ".json")).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def grow(request, out):
    folder = Path(out).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    save(folder, "request", design(request))
    save(folder, "genome", founder())
    results = run("kraken/forecast-test.mjs", folder / "genome.json")
    save(folder, "results", results)
    return {"study": "free swimmer forecast", "swims": len(results["rows"]) * 2}


def verify(out):
    folder = Path(out).resolve()
    def read(key):
        return json.loads((folder / (key + ".json")).read_bytes())
    if read("request") != design(read("request")["request"]) or read("genome") != founder():
        raise ValueError("Different intake or genome")
    if run("kraken/forecast-test.mjs", folder / "genome.json") != read("results"):
        raise ValueError("Different swim")
    return {"replayed": True, "open": read("request")["open"]}
