"""Check the exact compiler graph in Lean and export calibration and Bayesian results."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from bump_bayes import dot, export
from compile_probe import HERE, bench, load_graph


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="Path to Lean 4")
    parser.add_argument("bumps", type=Path, help="Raw soft-dodge recordings")
    args = parser.parse_args()
    graph = load_graph()
    try:
        version = subprocess.check_output([args.lean, "--version"], text=True).strip()
        with TemporaryDirectory() as temp:
            path = Path(temp) / "Compiled.lean"
            path.write_text(graph.lean_source(), encoding="utf-8")
            subprocess.run([args.lean, "--root=" + temp, str(path)], cwd=temp, check=True)
    except FileNotFoundError:
        parser.error("Lean 4 is required; pass its executable with --lean")
    print(f"Compiled graph checked with {version}", flush=True)

    assessment = bench(graph)
    print("Exact and shelf calibration probes complete", flush=True)
    network = export(json.loads(args.bumps.read_text(encoding="utf-8")))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    with (output / f"bump_graph_{stamp}.json").open("x", encoding="utf-8") as file:
        json.dump(dict(graph=graph.spec, lean=version, source=args.bumps.name,
                       calibration=assessment, bayesian_network=network),
                  file, indent=1, allow_nan=False)
        file.write("\n")
    for label, parents in (("temporal", network["temporal"]["parents"]),
                           ("response", network["horizon"]["parents"])):
        with (output / f"bump_{label}_{stamp}.dot").open("x", encoding="utf-8") as file:
            file.write(dot(parents))
    print(output / f"bump_graph_{stamp}.json", flush=True)


if __name__ == "__main__":
    main()
