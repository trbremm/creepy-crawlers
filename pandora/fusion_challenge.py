"""Rebuild protected subjects, save local checkpoints and test independent interventions."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
import subprocess
from .fusion_memory import FILES, ROOT, fusion_memory, worker


def study(seed, dest, checkpoints):
    board = fusion_memory.grow(fusion_memory.write())
    data = worker(board=board, seed=seed, protectedHistory=True, suite="quick")
    saved = data["resume"]["state"]
    prior = json.loads((ROOT/f"fusion/memory/protected{seed}.json").read_bytes())
    for k in ("history","parents","newPort","temporal"):
        if data["report"][k] != prior["report"][k]:
            raise ValueError(f"History mismatch {seed} {k}")
    path = checkpoints/f"seed{seed}.json"
    with path.open("x", encoding="utf8") as f:
        json.dump(saved, f, allow_nan=False)
    js = "pandora/fusion_challenge.mjs"
    cmd = ["node", "--permission", *["--allow-fs-read="+x for x in (*FILES,js)], js]
    output = json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=600,
        input=json.dumps(dict(state=json.loads(path.read_bytes()),board=board,seed=seed)).encode()))
    with (dest/f"{seed}.json").open("x", encoding="utf8") as f:
        json.dump(output, f, indent=2, allow_nan=False)
        f.write("\n")
    return seed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dest", type=Path)
    parser.add_argument("checkpoints", type=Path)
    args = parser.parse_args()
    args.dest.mkdir(parents=True, exist_ok=False)
    args.checkpoints.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(3) as pool:
        print(list(pool.map(lambda i: study(i,args.dest,args.checkpoints), (101,103,107))))
