"""Reproduce the selection run and intervene only at the final room."""

import argparse
import json
from pathlib import Path

from .dungeon_child import Ring, Rolling, read
from .dungeon_keep import BASE, expedition, menu, reverse
from .growth import ENV, WINDOW, Slot, emit, fingerprint, local_server


def calls(file):
    return [json.loads(s) for s in file.read_text().splitlines()]


def check(folder, size=None):
    run = read(folder / "run.json")
    costs = iter(k for h in run["history"] for k in h["costs"])
    rows = iter(calls(folder / "calls.jsonl"))

    def replay(kind, prompt, n):
        row = next(rows)
        if (row["kind"], row["prompt"], row["n"]) != (kind, prompt, n):
            raise ValueError("Transcript mismatch")
        if size and row["tokens"] != size(prompt):
            raise ValueError("Incorrect token count")
        return row["answer"]

    def measure(line):
        count = next(costs)
        if size and size(line) != count:
            raise ValueError("Incorrect journal size")
        return count

    result = expedition(replay, measure)
    if result != run or next(costs, None) is not None:
        raise ValueError("Outcome mismatch")
    flips = reverse(run["decisions"], replay)
    if flips != read(folder / "reverse.json") or next(rows, None) is not None:
        raise ValueError("Reverse control mismatch")
    return run


def split(prompt):
    prefix, rest = prompt.split("<|im_start|>user\n", 1)
    memory, scene = rest.split("\nNew descent. Recent events:", 1)
    return prefix, memory, scene


def moved(decisions, flips, ask):
    results = []
    for d, flip in zip(decisions, flips, strict=True):
        opts = d["choices"]
        if d["index"] * 2 != len(opts) - 1:
            results.append(dict(method="reverse", **flip))
        else:
            rotated = opts[1:] + opts[:1]
            i = int(ask(menu(rotated), len(opts))) - 1
            results.append(
                dict(method="rotate", index=i, erased=rotated[i], same=rotated[i] == d["erased"])
            )
    return results


def counterfactual(folder, intervene, size, *, ring_type=Ring, room="Undertow"):
    base = read(BASE / "setup.json")
    budget = read(BASE / "ring.json")["budget"]
    fifo = ring_type(budget, size)
    fifo.records.extend(base["memory"].splitlines())
    actual = iter(row for row in calls(folder / "calls.jsonl") if row["kind"] == "party")
    fen = calls(BASE / "calls.jsonl")[0]
    started = False
    first = True

    def choose(prompt, n):
        nonlocal first, started
        if first:
            first = False
            return fen["answer"]
        if not started:
            row = next(actual)
            a, _, c = split(row["prompt"])
            x, _, z = split(prompt)
            if (a, c, row["n"]) != (x, z, n):
                raise ValueError("Non-memory state changed")
            if f"<|im_start|>user\n{room}. Resistance " not in z:
                return row["answer"]
            started = True
        return intervene(prompt, n)

    result = Rolling(choose, base, fifo).play()
    if not started:
        raise ValueError("No final room")
    return result


def run(folder):
    if fingerprint(ENV / "models/qwen.gguf") != read(folder / "setup.json")["model"]:
        raise ValueError("Model changed")
    with (
        local_server(folder) as server,
        (folder / "control.jsonl").open("x", encoding="utf-8") as log,
    ):
        slot = Slot(*server)
        outcome = check(folder, slot.size)

        def intervene(prompt, n):
            if slot.size(prompt) + 1 > WINDOW:
                raise ValueError("Over limit")
            data = slot.post(
                "/completion",
                prompt=prompt,
                n_predict=1,
                temperature=0,
                seed=1,
                grammar=f"root ::= [1-{n}]",
                cache_prompt=True,
                id_slot=0,
            )
            if data.get("truncated"):
                raise RuntimeError("Truncated")
            answer = data["content"].strip()
            print(json.dumps(dict(prompt=prompt, n=n, answer=answer)), file=log, flush=True)
            return answer

        sizes = []

        def count(s):
            sizes.append(slot.size(s))
            return sizes[-1]

        result = counterfactual(folder, intervene, count)
        emit(folder / "control.json", dict(result=result, sizes=sizes))
        print(result["events"][-8:])
        movement = moved(outcome["decisions"], read(folder / "reverse.json"), intervene)
        emit(folder / "moved.json", movement)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    run(p.parse_args().folder)
