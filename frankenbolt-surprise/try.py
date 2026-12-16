"""Try a different force without modifying the saved experiment."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from mendel import rare
from pandora.surprise import experiment, FORKS

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("seed", type=int)
parser.add_argument("force", type=float)
args = parser.parse_args()
board = rare.grow(json.loads((root/"result/genome.json").read_bytes()))
with tempfile.TemporaryDirectory() as work:
    rows = experiment(board, args.seed, Path(work), args.force)
print("Turns away from experienced side / 32")
print("recall    branch    credit   now  later  wake  rest  replay  prune  both")
for row in rows:
    label = "blocked" if row["blocked"] else "open"
    print(f'{label:9} {row["mode"]:8} {row["immediate"]["credit"]:7.3f}',
          *(f'{row[k]["avoid"]:5}' for k in ("immediate","later",*FORKS)))
