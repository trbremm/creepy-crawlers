"""Independent dusk starts, frozen after the first comparison."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from mendel import aurora, lumen, lumen_release
from .dreamscape import ROOT, worker_command


def fresh(job):
    seed, terrain = job
    boards = {m.__name__.split(".")[-1]: m.grow(m.write()) for m in (aurora, lumen, lumen_release)}
    data = dict(seed=seed, terrain=terrain, boards=boards)
    return json.loads(subprocess.check_output(worker_command(boards, "aurora_fresh"),
        cwd=ROOT, timeout=300, input=json.dumps(data, allow_nan=False).encode()))


if __name__ == "__main__":
    path = ROOT/"frankenbolt-aurora"/"fresh.json"
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(fresh, [(s,t) for t in (False, True) for s in range(4901,4907)]))
    if path.exists():
        if json.loads(path.read_bytes()) != rows:
            raise ValueError("Fresh replay mismatch")
    else:
        path.write_text(json.dumps(rows, indent=2)+"\n", encoding="utf8")
    for terrain in (False, True):
        for name in rows[0]["results"]:
            cases = [r["results"][name] for r in rows if r["terrain"] == terrain]
            print(terrain, name, {k:sum(r[k] for r in cases) for k in cases[0]})
