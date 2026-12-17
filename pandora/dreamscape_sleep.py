"""Opt-in sleep/wake experiment. Source checkpoints are read-only."""
import argparse
import json
from pathlib import Path
import subprocess
from mendel import dreamscape
from .dreamscape import ROOT, worker_command, roster, put


def run(boards, **query):
    cmd = worker_command(boards, "sleep")
    data = json.dumps(dict(boards=boards, **query), allow_nan=False).encode()
    return json.loads(subprocess.check_output(cmd, input=data, cwd=ROOT, timeout=600))


def save(file, value):
    put(file, json.dumps(value, allow_nan=False, separators=(",", ":")))


def sleeper_boards():
    return {k: dreamscape.grow_sleeper(dreamscape.sleep_card(k)) for k in dreamscape.READERS}


def continue_cycles(source, folder, count, seed):
    """Continue from either a growing or compact checkpoint without the reference group."""
    if count < 1:
        raise ValueError("Choose at least one cycle")
    boards = sleeper_boards()
    states = json.loads(source.read_bytes())["states"]
    if set(states) != set(boards):
        raise ValueError("Expected the three growing readers")
    folder.mkdir(parents=True, exist_ok=False)
    packed = run(boards, states=states, sleep=True)
    save(folder/"sleep-0.json", packed)
    for i in range(count):
        states = json.loads((folder/f"sleep-{i}.json").read_bytes())["states"]
        awake = run(boards, states=states, seed=seed+i, index=i)
        packed = run(boards, states=awake["states"], sleep=True)
        for row in awake["stats"].values():
            row.pop("commands")
        packed["previous"] = dict(seed=seed+i, stats=awake["stats"])
        save(folder/f"sleep-{i+1}.json", packed)
        print(i+1, packed["stats"], flush=True)


def experiment(source, folder):
    folder.mkdir(parents=True, exist_ok=False)
    parents = roster(True)
    sleepers = sleeper_boards()
    original = json.loads(source.read_bytes())["states"]
    if set(original) != set(parents):
        raise ValueError("Expected the three growing readers")
    copies = original
    report = []
    for i in range(3):
        packed = run(sleepers, states=copies, sleep=True)
        path = folder/f"sleep-{i}.json"
        save(path, packed)
        copies = json.loads(path.read_bytes())["states"]
        print("sleep", i, packed["stats"], flush=True)
        world = dict(seed=201217+i, index=i)
        wake = run(sleepers, states=copies, **world)
        if i == 0 and run(sleepers, states=copies, **world) != wake:
            raise ValueError("Restart mismatch")
        ref = run(parents, states=original, sleepers=sleepers, copies=copies, **world)
        for k in parents:
            before, after = ref["stats"][k], wake["stats"][k]
            a, b = before.pop("commands"), after.pop("commands")
            after["changed"] = sum(x != y for x, y in zip(a, b, strict=True))
            print(i, k, after["changed"], before["forecast"], after["forecast"], flush=True)
        report.append(dict(seed=world["seed"], packed=packed["stats"],
                           full=ref["stats"], wake=wake["stats"]))
        original, copies = ref["states"], wake["states"]
        save(folder/"awake.json", wake)
        put(folder/"sleep-report.json", json.dumps(report, indent=2))
    save(folder/"sleep-3.json", run(sleepers, states=copies, sleep=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cycles", type=int, help="Run compact copies only, resuming from source")
    parser.add_argument("--seed", type=int, default=202700, help="First seed for --cycles")
    args = parser.parse_args()
    if args.cycles is None:
        experiment(args.source, args.folder)
    else:
        continue_cycles(args.source, args.folder, args.cycles, args.seed)
