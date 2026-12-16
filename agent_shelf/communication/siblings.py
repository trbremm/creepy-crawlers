"""Frozen shared prefixes plus one address-local text suffix. No weight updates."""

import argparse
import json
from pathlib import Path

from .fringes import compile_contexts, grow, stream
from .growth import ENV, Slot, emit, fingerprint, local_server
from .plastic import Bench, example, question
from .sharing import PAIRS

FRESH = [(1, 5), (5, 1), (2, 8), (8, 2), (4, 6), (6, 4), (7, 9), (9, 7)]
LESSONS = [(6, 5), (1, 4), (8, 7), (2, 3)]


def suffix(column):
    return "".join(example((i, "field", "moss", x, y, column)) for i, (x, y) in enumerate(LESSONS))


def score(answers, column):
    return [int(a == str(pair[column])) for a, pair in zip(answers, PAIRS + FRESH, strict=True)]


def address_control(child, twin, base):
    """Keep content fixed, change the logical-to-physical map only."""
    bank = [child, twin]

    def evaluate(storage, addresses):
        bound = [storage[i] for i in addresses]
        return sum(score(bound[0], 1 - base)) + sum(score(bound[1], base))

    mapping = [0, 1]
    original = evaluate(bank, mapping)
    rename = evaluate(bank[::-1], mapping[::-1])
    mapping.reverse()
    swapped = evaluate(bank, mapping)
    mapping.reverse()
    restored = evaluate(bank, mapping)
    return dict(correct=original, renamed=rename, swapped=swapped, restored=restored)


def compare(rows):
    results = []
    for base in (0, 1):
        alt = 1 - base
        old = rows[f"before{base}"]
        twin = rows[f"twin{base}"]
        if old != twin:
            raise ValueError("Sibling changed")
        for arm, child in [
            ("append", rows[f"child{base}"]),
            ("same", rows[f"same{base}"]),
            ("switch", rows[f"before{alt}"]),
            ("unchanged", old),
        ]:
            targeted = score(child, alt)
            preserved = score(twin, base)
            results.append(
                dict(
                    base=base,
                    arm=arm,
                    first=sum(targeted[:8]),
                    fresh=sum(targeted[8:]),
                    changed=sum(a != b for a, b in zip(child, twin)),
                    **address_control(child, twin, base),
                    both=sum(x * y for x, y in zip(targeted, preserved)),
                )
            )
    return results


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    data = stream(11)
    contexts = compile_contexts(grow(data[:384], data[384:512], "uniform"), data)
    prompts = [c["prompt"] for c in contexts[:2]]
    bench = Bench(out)
    snapshots = []
    rows = {}

    def read(label, i, tail):
        slot = snapshots[i]
        info = bench.slot.snapshot("restore", slot["filename"])
        if info["n_restored"] != slot["n_saved"]:
            raise ValueError("Incomplete prefix")
        rows[label] = [
            bench.ask(prompts[i] + tail + question(("", "field", "moss", x, y, None)), "probe")
            for x, y in PAIRS + FRESH
        ]
        print(label, "".join(rows[label]), flush=True)
        emit(out / "reads.json", rows)

    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        for i, prompt in enumerate(prompts):
            bench.ask(prompt, "prime", cache=False)
            path = out / f"base-{i}.bin"
            saved = bench.slot.snapshot("save", path.name)
            snapshots.append(dict(saved, digest=fingerprint(path)))
            read(f"before{i}", i, "")
        emit(
            out / "branches.json",
            {
                f"{arm}{i}": dict(address=i, suffix=suffix(col))
                for i in (0, 1)
                for arm, col in (("child", 1 - i), ("same", i))
            },
        )
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        branches = json.loads((out / "branches.json").read_text())
        for i in (0, 1):
            for name in ("child", "same") if i == 0 else ("same", "child"):
                k = f"{name}{i}"
                read(k, branches[k]["address"], branches[k]["suffix"])
            read(f"twin{i}", i, "")
    for slot in snapshots:
        if fingerprint(out / slot["filename"]) != slot["digest"]:
            raise ValueError("Changed snapshot")
    emit(
        out / "result.json",
        dict(
            model=fingerprint(ENV / "models/qwen.gguf"), snapshots=snapshots, results=compare(rows)
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    run(p.parse_args().out)
