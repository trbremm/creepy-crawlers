"""Run python -B -m ouroboros.local_time with numpy and node."""
from pathlib import Path
import json
import subprocess
import sys
from mendel.ouro_temporal import write, grow


if __name__ == "__main__":
    try:
        grow(dict(write(), schedule=[100]))
    except ValueError:
        pass
    else:
        raise AssertionError("external timing accepted")
    board = grow(write())
    root = Path(__file__).resolve().parents[1]
    result = subprocess.check_output(["node", "ouroboros/local_time.mjs", *sys.argv[1:]], cwd=root,
                                     input=json.dumps(board).encode())
    print(result.decode().strip())
