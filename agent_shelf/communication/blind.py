"""Infer a hidden address from one verified response. No key is sent to the selector."""

import argparse
import json
from itertools import product
from pathlib import Path

from .fringes import compile_contexts, grow, stream
from .growth import ENV, Slot, emit, fingerprint, local_server
from .live import chat_prompt
from .plastic import Bench, question

TEACH = [(1, 2), (4, 8), (9, 5), (3, 7), (5, 5), (7, 7)]
EXAM = [(1, 9), (9, 1), (3, 4), (4, 3), (5, 8), (8, 5), (2, 6), (6, 2)]
SYSTEM = (
    "Choose the memory that returned the verified number. Reply A or B. "
    "If both match or neither matches reply ?."
)
LESSON = "A=6 B=3 verified=6 answer=A\nA=2 B=8 verified=8 answer=B\nA=4 B=4 verified=4 answer=?\n"
GRAMMAR = 'root ::= "A" | "B" | "?"'


def item(values, verified, reverse):
    names = "BA" if reverse else "AB"
    return " ".join(f"{n}={values[n]}" for n in names) + f" verified={verified} answer="


def infer(slot, prompt, cache, log):
    if prompt not in cache:
        params = dict(
            prompt=prompt,
            temperature=0,
            seed=1,
            n_predict=1,
            grammar=GRAMMAR,
            cache_prompt=True,
            id_slot=0,
        )
        data = slot.post("/completion", **params)
        answer = data["content"].strip()
        if answer not in ("A", "B", "?") or data.get("truncated"):
            raise ValueError("Invalid selector response")
        row = dict(id=len(cache), params=params, answer=answer, timings=data["timings"])
        print(json.dumps(row), file=log, flush=True)
        cache[prompt] = row
    return cache[prompt]


def cases(reads):
    for i, (x, y) in enumerate(TEACH):
        goals = [("tie", x)] if x == y else [("X", x), ("Y", y)]
        if i < 2:
            goals.append(("neither", 6))
        for goal, target in goals:
            for swap, reverse in product(range(2), repeat=2):
                values = {"A": reads[swap][i], "B": reads[1 - swap][i]}
                yield dict(
                    i=i,
                    goal=goal,
                    target=str(target),
                    swap=swap,
                    reverse=reverse,
                    values=values,
                    item=item(values, target, reverse),
                )


def test_memories(bench, prompts, pairs, snapshots):
    reads = []
    for i, prompt in enumerate(prompts):
        snap = snapshots[i]
        info = bench.slot.snapshot("restore", snap["filename"])
        if info["n_restored"] != snap["tokens"]:
            raise ValueError("Incomplete restoration")
        reads.append(
            [
                bench.ask(prompt + question(("", "field", "moss", x, y, None)), "probe")
                for x, y in pairs
            ]
        )
    return reads


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    data = stream(11)
    prompts = [
        c["prompt"] for c in compile_contexts(grow(data[:384], data[384:512], "uniform"), data)[:2]
    ]
    bench = Bench(out)
    snapshots = []
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        for i, prompt in enumerate(prompts):
            bench.ask(prompt, "prime", cache=False)
            path = out / f"slot-{i}.bin"
            saved = bench.slot.snapshot("save", path.name)
            snapshots.append(
                dict(filename=path.name, tokens=saved["n_saved"], digest=fingerprint(path))
            )
        reads = test_memories(bench, prompts, TEACH, snapshots)
        emit(
            out / "training.json",
            dict(model=fingerprint(ENV / "models/qwen.gguf"), reads=reads, snapshots=snapshots),
        )
        print("memory replies", reads, flush=True)
        choices = []
        cache = {}
        with (out / "selector.jsonl").open("x") as log:
            for mode, examples in (("bare", ""), ("examples", LESSON)):
                for case in cases(reads):
                    call = infer(
                        bench.slot, chat_prompt(SYSTEM, examples + case["item"]), cache, log
                    )
                    choices.append(dict(case, mode=mode, choice=call["answer"], call=call["id"]))
                print(mode, len(cache), flush=True)
        emit(out / "choices.json", choices)
    frozen = fingerprint(out / "choices.json")
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        answers = test_memories(bench, prompts, EXAM, snapshots)
        emit(out / "exam.json", dict(frozen=frozen, answers=answers))
        print("exam", answers)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args().out)
