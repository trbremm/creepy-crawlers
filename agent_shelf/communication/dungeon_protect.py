"""Replay the same experiences. Name one record to protect, then play the final room live."""

import argparse
import json
from pathlib import Path

from .dungeon import OATH
from .dungeon_child import Ring, read
from .dungeon_keep_check import counterfactual
from .growth import ENV, WINDOW, Slot, emit, fingerprint, local_server
from .live import chat_prompt


def title(record):
    return record.split(".")[0]


def protect(records, ask):
    names = list(map(title, records))
    if len(set(names)) != len(names):
        raise ValueError("Ambiguous names")
    prompt = chat_prompt(
        OATH + " You are the expedition's shared memory.",
        "Which one journal entry will you protect for future use? Reply with its title only.\n"
        + "\n".join(records),
    )
    grammar = "root ::= " + " | ".join(json.dumps(name) for name in sorted(names))
    chosen = ask(prompt, grammar, 16)
    return records[names.index(chosen)]


class Protected(Ring):
    def __init__(self, budget, size, ask):
        super().__init__(budget, size)
        self.ask = ask
        self.votes = []

    def push(self, line):
        self.records.append(line)
        if self.size(self.text()) <= self.budget:
            return
        options = list(self.records)
        winner = protect(options, self.ask)
        while self.size(self.text()) > self.budget:
            self.records.remove(next(r for r in self.records if r != winner))
        self.votes.append(dict(options=options, keep=winner, remaining=self.text()))


def trial(folder, ask, size):
    def make(budget, measure):
        nonlocal ring
        ring = Protected(budget, measure, ask)
        return ring

    ring = None

    def action(prompt, n):
        return ask(prompt, f"root ::= [1-{n}]", 1)

    result = counterfactual(folder, action, size, ring_type=make)
    for vote in ring.votes:
        opts = vote["options"]
        moved = opts[1:] + opts[:1]
        vote["rotated"] = protect(moved, ask)
    return dict(result=result, votes=ring.votes)


def run(folder):
    if fingerprint(ENV / "models/qwen.gguf") != read(folder / "setup.json")["model"]:
        raise ValueError("Different model")
    with (
        local_server(folder) as server,
        (folder / "names.jsonl").open("x", encoding="utf-8") as log,
    ):
        slot = Slot(*server)

        def ask(prompt, grammar, limit):
            if slot.size(prompt) + limit > WINDOW:
                raise ValueError("Too long")
            data = slot.post(
                "/completion",
                prompt=prompt,
                n_predict=limit,
                temperature=0,
                seed=1,
                grammar=grammar,
                cache_prompt=True,
                id_slot=0,
            )
            if data.get("truncated"):
                raise RuntimeError("Truncated")
            answer = data["content"].strip()
            print(
                json.dumps(dict(prompt=prompt, grammar=grammar, limit=limit, answer=answer)),
                file=log,
                flush=True,
            )
            print(answer, flush=True)
            return answer

        sizes = []

        def measure(s):
            sizes.append(slot.size(s))
            return sizes[-1]

        outcome = trial(folder, ask, measure)
        emit(folder / "names.json", dict(outcome, sizes=sizes))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    run(p.parse_args().folder)
