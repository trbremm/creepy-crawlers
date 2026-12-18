"""Run python -B -m pandora.lesson_passive and compare parsed JSON."""
from concurrent.futures import ThreadPoolExecutor
import json

from .hive_school import call, roster, worker_command, room, ROOT, SEEDS
from .lesson_trace import OFFSET


def measure(pair):
    case, previous = pair
    seed = case["seed"]
    boards = roster(include_aurora=True)
    cmd = worker_command(boards, "school")
    cmd.insert(2, "--allow-fs-read=pandora/lesson_passive.mjs")
    cmd[-1] = cmd[-1].replace("./pandora/dreamscape_school.mjs", "./pandora/lesson_passive.mjs")
    data = call(cmd, dict(boards=boards, seed=seed, offset=OFFSET, gripOffset=case["gripOffset"]))
    row = data["row"]
    if row["shifted"] != previous["practice"]["passive"] or seed != previous["seed"]:
        raise ValueError("Passive replication diverged")
    for key, state in data["states"].items():
        if room(seed, 7, state, OFFSET, corner=True)["row"] != row["corners"][key]:
            raise ValueError(f"Restart diverged for {seed} {key}")
    return dict(row, restartMatched=True)


def main():
    source = ROOT / "frankenbolt-aurora"
    cases = json.loads((source / "exposure.json").read_bytes())
    previous = json.loads((source / "lesson-trace.json").read_bytes())
    if tuple(c["seed"] for c in cases) != SEEDS or tuple(previous["offset"]) != OFFSET:
        raise ValueError("Changed baseline")
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(measure, zip(cases, previous["rows"], strict=True)))
    print(json.dumps(dict(offset=OFFSET, rows=rows), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
