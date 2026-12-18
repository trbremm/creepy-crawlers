"""Reproduce the Fusion memory school and its sibling controls offline."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import subprocess
from mendel import fusion_memory

ROOT = Path(__file__).resolve().parents[1]
GOAL = "Preserve independently acquired predictions and learn across two fused Voice pairs"
FILES = ("pandora/fusion_memory.mjs", "volumes/fusion_memory.mjs",
         "volumes/fusion_sheet.mjs", "volumes/voice.mjs")
SEEDS = (11, 29, 47, 101, 103, 107)


def worker(**payload):
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES], FILES[0]]
    data = json.dumps(payload, allow_nan=False).encode()
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=600, input=data))


def study(request, out, replay=False):
    if request != GOAL:
        raise ValueError("Unexpected school")
    out = Path(out)
    if not replay:
        out.mkdir(parents=True, exist_ok=False)

    def record(name, value):
        path = out / (name+".json")
        if replay:
            if json.loads(path.read_bytes()) != value:
                raise ValueError("Mismatch "+name)
        else:
            with path.open("x", encoding="utf8") as f:
                json.dump(value, f, allow_nan=False, separators=(",", ":"))
                f.write("\n")
    card = fusion_memory.write()
    board = fusion_memory.grow(card)
    files = (*FILES, "mendel/fusion_memory.py", "mendel/fusion.py", "mendel/voice.py",
             "pandora/fusion_memory.py")
    record("request", dict(operation="pandora/fusion_memory.py", goal=GOAL, request=request,
           development=list(SEEDS[:3]), held=list(SEEDS[3:]),
           hashes={p:hashlib.sha256((ROOT/p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                   for p in files}))
    record("genome", card)

    def run(job):
        seed, protection = job
        name = ("protected" if protection else "open")+str(seed)
        opts = dict(board=board, seed=seed, protectedHistory=protection,
                    suite="full" if protection else "quick")
        data = worker(**opts)
        saved = data.pop("resume")
        # A fresh worker receives only validated anatomy and numeric state.
        if data["report"] != worker(**opts, resume=saved):
            raise ValueError("Restart drift "+name)
        record(name, data)
        r = data["report"]
        return name, [r[key]["hits"] for key in ("parents","newPort","opposite","blank")]
    with ThreadPoolExecutor(3) as pool:
        scores = dict(pool.map(run, [(seed,p) for seed in SEEDS for p in (True,False)]))
    record("scores", scores)
    return scores


def grow(request, out):
    return study(request, out)


def verify(folder):
    return study(GOAL, folder, True)
