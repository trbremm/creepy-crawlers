"""Share frozen model prefixes while keeping every routing address."""

import argparse
import json
from pathlib import Path

from .fringes import compile_contexts, grow, route, stream
from .growth import ENV, Slot, emit, fingerprint, local_server
from .plastic import Bench, question

PAIRS = [(2, 9), (9, 2), (4, 7), (7, 4), (1, 8), (8, 1), (3, 6), (6, 3)]


def addresses(contexts):
    prompts = {}
    return [prompts.setdefault(c["prompt"], c["id"]) for c in contexts]


def replay(nodes, exam, answers, removed=None):
    hits = 0
    affected = 0
    for row in exam:
        address = route(nodes, row)
        if address == removed:
            address = nodes[address]["parent"]
            affected += 1
        hits += sum(
            reply == str(pair[row[-1]]) for pair, reply in zip(PAIRS, answers[address], strict=True)
        )
    return dict(correct=hits, total=len(exam) * len(PAIRS), rerouted=affected)


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    data = stream(11)
    nodes = grow(data[:384], data[384:512], "uniform")
    contexts = compile_contexts(nodes, data)
    private = list(range(len(nodes)))
    shared = addresses(contexts)
    bench = Bench(out)
    snapshots = []
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        for c in contexts:
            bench.ask(c["prompt"], "prime", cache=False)
            path = out / f"slot-{c['id']}.bin"
            saved = bench.slot.snapshot("save", path.name)
            snapshots.append(
                dict(
                    name=path.name,
                    size=path.stat().st_size,
                    tokens=saved["n_saved"],
                    digest=fingerprint(path),
                )
            )
    results = {}
    for name, mapping in (("private", private), ("shared", shared)):
        # Fresh process per arm, restore a clean snapshot before querying each address.
        answers = []
        with local_server(out, slot_dir=out) as server:
            bench.slot = Slot(*server)
            for i, index in enumerate(mapping):
                snap = snapshots[index]
                info = bench.slot.snapshot("restore", snap["name"])
                if info["n_restored"] != snap["tokens"]:
                    raise ValueError("Incomplete restoration")
                answers.append(
                    [
                        bench.ask(
                            contexts[i]["prompt"] + question(("", "field", "moss", x, y, None)),
                            "probe",
                        )
                        for x, y in PAIRS
                    ]
                )
                print(name, i, answers[-1], flush=True)
        results[name] = dict(
            mapping=mapping,
            answers=answers,
            storage=sum(snapshots[k]["size"] for k in set(mapping)),
            replay=replay(nodes, data[512:], answers),
        )
    calls = [
        json.loads(line)
        for line in (out / "calls.jsonl").read_text().splitlines()
        if json.loads(line)["role"] == "probe"
    ]
    reused = [r["timings"]["cache_n"] for r in calls[:: len(PAIRS)]]
    if min(reused) <= 0:
        raise ValueError("No reused prefix")
    a, b = results["private"]["answers"], results["shared"]["answers"]
    results.update(
        matches=sum(x == y for u, v in zip(a, b) for x, y in zip(u, v)),
        snapshots=snapshots,
        first_cache_hits=reused,
        model=fingerprint(ENV / "models/qwen.gguf"),
        deletions={str(i): replay(nodes, data[512:], b, i) for i in private[1:]},
    )
    emit(out / "sharing.json", results)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    run(p.parse_args().out)
