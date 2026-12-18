"""Trace the effect of shifted grip, then repeat the corner in fresh workers."""
import json
from pathlib import Path
from .hive_school import call, roster, worker_command, room, ROOT, SEEDS

OFFSET = (.013, -.029)


def trace(case):
    boards = roster(include_aurora=True)
    cmd = worker_command(boards, "school")
    cmd.insert(2, "--allow-fs-read=pandora/lesson_trace.mjs")
    cmd[-1] = cmd[-1].replace("./pandora/dreamscape_school.mjs", "./pandora/lesson_trace.mjs")
    seed = case["seed"]
    data = call(cmd, dict(boards=boards, seed=seed, offset=OFFSET, gripOffset=case["gripOffset"]))
    row = data["row"]
    if row["practice"]["shifted"] != case["child"] or row["originalSlip"] != case["originalSlip"]:
        raise ValueError("Archived exposure changed")
    probes = [room(seed, 7, state, OFFSET, corner=True)["row"] for state in data["states"]]
    row["restartMatched"] = probes == [row["corner"][k] for k in ("original", "shifted")]
    return row


def main():
    cases = json.loads((ROOT / "frankenbolt-aurora/exposure.json").read_bytes())
    if tuple(c["seed"] for c in cases) != SEEDS:
        raise ValueError("Exposure roster changed")
    rows = [trace(c) for c in cases]
    print(json.dumps(dict(offset=OFFSET, rows=rows), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
