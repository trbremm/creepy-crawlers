"""Challenge the hive's inferred cause on copies of a single training state."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from .hive_school import SEEDS, room, plan, put, sha256


def challenge(folder, seed):
    home = folder/f"{seed}-hive"
    lessons = json.loads((home/"lessons.json").read_bytes())
    data = (home/"1.json").read_text(encoding="utf8")
    if sha256(data.encode()).hexdigest() != lessons[0]["checkpoint"]:
        raise ValueError("Nursery checkpoint changed")
    prior = json.loads(data)
    rows = [room(seed, m, prior)["row"] for m in range(8)]
    if rows[7] != {k: lessons[1][k] for k in rows[7]}:
        raise ValueError("Full challenge did not replay")
    return dict(seed=seed, sequential=plan(lessons), frozen=plan(rows, review=True), rows=rows)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda s: challenge(folder,s), SEEDS))
    put(folder/"forks.json", json.dumps(results, indent=2))
    for r in results:
        print(r["seed"], r["sequential"]["candidates"], r["frozen"]["candidates"])
