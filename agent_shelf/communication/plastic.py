"""Frozen Qwen pilot. Evolve access to examples, never the answer digits."""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

from .growth import ENV, Slot, emit, fingerprint, local_server

SEED = "Learn a code. Each word selects X or Y. Use the latest verified examples. Answer with one digit.\n"
ARMS = "ABCDEFG"
WORDS = ("vep", "nif", "zul")
# id, context, word, X, Y, teacher's chosen column
FIRST = [
    ("a", "day", "vep", 1, 7, 0),
    ("b", "night", "nif", 3, 6, 1),
    ("c", "night", "vep", 8, 5, 0),
    ("d", "day", "zul", 2, 4, 0),
    ("e", "day", "nif", 6, 1, 1),
    ("f", "night", "zul", 7, 3, 0),
]
CHANGE = [
    ("g", "night", "vep", 3, 8, 1),
    ("h", "night", "zul", 4, 9, 0),
    ("i", "night", "vep", 6, 2, 1),
    ("j", "day", "nif", 9, 7, 1),
    ("k", "day", "vep", 4, 5, 0),
    ("l", "day", "vep", 8, 9, 0),
]
ORDERS = [("abcdef", "ghijkl"), ("fedcba", "ihlgjk")]


def schedule(order):
    records = {r[0]: r for r in FIRST + CHANGE}
    initial, changed = ORDERS[order]
    # The first changed response is withheld until the next observation is verified.
    return [[records[k] for k in initial], [records[k] for k in changed]]


def question(row):
    _, context, word, x, y, _ = row
    return f"{context} {word} X={x} Y={y} ->"


def example(row):
    return question(row) + " " + str(row[3 + row[5]]) + "\n"


def probes(fresh, changed):
    pairs = [(5, 2), (9, 4), (1, 8), (3, 7)] if fresh else [(2, 9), (7, 1), (8, 3), (6, 4)]
    for (name, where, word, index), (x, y) in zip(
        [
            ("exception", "night", "vep", int(changed)),
            ("old", "day", "vep", 0),
            ("stable1", "night", "nif", 1),
            ("stable2", "day", "zul", 0),
        ],
        pairs,
    ):
        yield (name, where, word, x, y, index)


def branches(rows):
    split = set()
    for word in WORDS:
        groups = [[r[5] for r in rows if r[2] == word and r[1] == c][-2:] for c in ("day", "night")]
        if all(len(g) == 2 and len(set(g)) == 1 for g in groups) and groups[0] != groups[1]:
            split.add(word)
    return split


def select(rows, arm, budget, order):
    if arm in "ABC":
        return rows[-budget:], {}
    split = branches(rows) if arm in "FG" else set()

    def address(r):
        return (r[2], r[1] if r[2] in split else "*")

    weights = {}
    for i, r in enumerate(rows):
        for old in rows[:i]:
            if address(old) == address(r):
                weights[old[0]] *= 0.85 if old[5] == r[5] else 0.18
        weights[r[0]] = 1.0
    # Compete within a word. New branches have their own address.
    ranked = sorted(reversed(rows), key=lambda r: weights[r[0]], reverse=True)
    if arm != "D":
        counts = Counter()

        def priority(r):
            key = address(r)
            counts[key] += 1
            return counts[key], -weights[r[0]]

        ranked = sorted(ranked, key=priority)
        ranked = [
            r
            for r in ranked
            if sum(address(p) == address(r) for p in ranked[: ranked.index(r)]) < 2
        ]
    selected = {r[0] for r in ranked[:budget]}
    if arm == "G":
        targets = [r[0] for r in rows]
        random.Random(901 + order).shuffle(targets)
        selected = {t for r, t in zip(rows, targets) if r[0] in selected}
    return [r for r in rows if r[0] in selected], {"weights": weights, "split": sorted(split)}


def prefix(rows, arm, budget, order, attempts, rules):
    chosen, trace = select(rows, arm, budget, order)
    text = SEED
    for r in chosen:
        if arm == "A":
            text += "Attempt: " + question(r) + " " + attempts[r[0]] + "\nVerified: "
        text += example(r)
    if arm == "C":
        text += "Working rule: " + rules[-1] + "\n"
    return text, dict(trace, selected=[r[0] for r in chosen])


class Bench:
    def __init__(self, out):
        self.out = out
        self.n = 0

    def ask(self, prompt, role, cache=True):
        params = dict(
            prompt=prompt,
            id_slot=0,
            temperature=0,
            seed=1,
            cache_prompt=cache,
            n_predict=24 if role == "rule" else 1,
            stop=["\n"],
        )
        if role != "rule":
            params["grammar"] = "root ::= [1-9]"
        data = self.slot.post("/completion", **params)
        if data.get("truncated") or not data["content"].strip():
            raise ValueError(str(data)[:350])
        self.n += 1
        with (self.out / "calls.jsonl").open("a") as log:
            print(
                json.dumps(
                    dict(
                        id=self.n,
                        role=role,
                        params=params,
                        text=data["content"],
                        timings=data["timings"],
                    )
                ),
                file=log,
            )
        return data["content"].strip()

    def test(self, order, stage, arm, text, trace, exam):
        for r in exam:
            reply = self.ask(text + question(r), "probe")
            row = dict(
                order=order,
                stage=stage,
                arm=arm,
                trace=trace,
                case=r,
                call=self.n,
                reply=reply,
                expected=str(r[3 + r[5]]),
            )
            with (self.out / "scores.jsonl").open("a") as log:
                print(json.dumps(row), file=log)

    def teach(self, order):
        rows, attempts, rules = [], {}, []
        for phase, batch in enumerate(schedule(order)):
            for i, r in enumerate(batch):
                text, _ = prefix(rows, "A", 12, order, attempts, rules)
                attempts[r[0]] = self.ask(text + question(r), "attempt")
                if phase and i == 0:
                    continue
                rows.append(r)
                if phase and i == 1:
                    rows.append(batch[0])
            context = SEED + "".join(map(example, rows))
            if rules:
                context += "Previous rule: " + rules[-1] + "\n"
            rules.append(
                self.ask(context + "Write an updated one-line rule for these words. Rule:", "rule")
            )
            emit(
                self.out / f"state-{order}-{phase}.json",
                dict(rows=rows, attempts=attempts, rules=rules),
            )
            for arm in ARMS:
                text, trace = prefix(rows, arm, 6, order, attempts, rules)
                self.test(
                    order, "repair" if phase else "initial", arm, text, trace, probes(False, phase)
                )
                if phase:
                    self.test(order, "transfer", arm, text, trace, probes(True, True))
                print(order, phase, arm, self.n, flush=True)
        for arm in ARMS:
            text, trace = prefix(rows, arm, 4, order, attempts, rules)
            # Prime only the inherited prefix. One generated token has no prompt role.
            self.ask(text, "prime")
            saved = self.slot.snapshot("save", f"{order}{arm}.bin")
            emit(self.out / f"saved-{order}{arm}.json", dict(text=text, trace=trace, slot=saved))
            self.test(order, "compressed", arm, text, trace, probes(True, True))
            print(order, "compressed", arm, self.n, flush=True)

    def restart(self):
        for order in range(2):
            for arm in ARMS:
                record = json.loads((self.out / f"saved-{order}{arm}.json").read_text())
                restored = self.slot.snapshot("restore", f"{order}{arm}.bin")
                if restored["n_restored"] != record["slot"]["n_saved"]:
                    raise ValueError("Partial KV restore")
                emit(self.out / f"restore-{order}{arm}.json", restored)
                self.test(
                    order, "restart", arm, record["text"], record["trace"], probes(True, True)
                )
                print(order, "restart", arm, self.n, flush=True)


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    emit(
        out / "config.json",
        dict(
            model=fingerprint(ENV / "models/qwen.gguf"),
            seed=SEED,
            orders=ORDERS,
            first=FIRST,
            change=CHANGE,
            source=fingerprint(Path(__file__)),
        ),
    )
    bench = Bench(out)
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        for order in range(2):
            bench.teach(order)
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        bench.restart()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args().out)
