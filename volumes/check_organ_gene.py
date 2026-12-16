"""Replay a frozen gene against live controls. Use --out with a new filename to save."""
import argparse
import json
from pathlib import Path
from . import artifacts
from .organ_swap import build, run_host


def main():
    here = Path(__file__).parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gene", type=Path, default=here/"results/organ_gene.json")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--wiring", action="store_true", help="Replay the original level rule's development hit")
    args = parser.parse_args()
    mode = "wiring" if args.wiring else "test"
    result = run_host(build(), ["node", str(here/"organ_gene.cjs"), mode, str(args.gene)])
    print(json.dumps(result.get("summary", result), indent=2))
    if args.out:
        artifacts.write(args.out, result)


if __name__ == "__main__":
    main()
