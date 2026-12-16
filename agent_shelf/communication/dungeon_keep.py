"""Let the party edit its own journal at each overflow. No future rooms in the menu."""

import argparse
import json
import random
from pathlib import Path

from .dungeon import OATH
from .dungeon_child import HERE, Rolling, parent, read
from .dungeon_replay import journal
from .growth import ENV, WINDOW, Slot, emit, fingerprint, local_server
from .live import chat_prompt

BASE = HERE / "dungeon_child_pilot/ring"


def menu(records):
    return chat_prompt(
        OATH + " You are the expedition's shared memory.",
        "Your journal is full. Erase one entry to keep the others for future decisions. Which entry can you spare? Reply with its number only.\n"
        + "\n".join(f"{i + 1} {line}" for i, line in enumerate(records)),
    )


class Selective:
    def __init__(self, source, budget, size, ask):
        self.budget = budget
        self.size = size
        self.ask = ask
        self.records = source["memory"].splitlines()
        self.history = []
        self.decisions = []

    def text(self):
        return "\n".join(self.records)

    def push(self, line):
        self.records.append(line)
        costs = [self.size(self.text())]
        while costs[-1] > self.budget:
            ids = list(range(len(self.records)))
            random.Random(681 + len(self.decisions)).shuffle(ids)
            choices = [self.records[i] for i in ids]
            idx = int(self.ask("erase", menu(choices), len(ids))) - 1
            if not 0 <= idx < len(ids):
                raise ValueError("Invalid deletion")
            drop = ids[idx]
            erased = self.records.pop(drop)
            self.decisions.append(
                dict(
                    choices=choices,
                    order=ids,
                    index=idx,
                    dropped=drop,
                    erased=erased,
                    step=len(self.history),
                )
            )
            costs.append(self.size(self.text()))
        self.history.append(dict(incoming=line, costs=costs, kept=self.text()))


def expedition(ask, size):
    pending, source, fen = parent()
    initial = read(BASE / "setup.json")
    if dict(source, memory=initial["memory"]) != initial:
        raise ValueError("Wrong baseline")
    ring = Selective(initial, read(BASE / "ring.json")["budget"], size, ask)
    turn = 0

    def act(prompt, n):
        nonlocal turn
        if turn < 2:
            old = (fen, pending)[turn]
            if prompt != old["prompt"].replace(source["memory"], initial["memory"], 1):
                raise ValueError("Different checkpoint")
        turn += 1
        if turn == 1:
            return fen["answer"]
        return ask("party", prompt, n)

    result = Rolling(act, initial, ring).play()
    return dict(result=result, history=ring.history, decisions=ring.decisions, budget=ring.budget)


def reverse(decisions, ask):
    rows = []
    for d in decisions:
        choices = d["choices"][::-1]
        i = int(ask("reverse", menu(choices), len(choices))) - 1
        rows.append(dict(erased=choices[i], same=choices[i] == d["erased"], index=i))
    return rows


def run(out):
    model = fingerprint(ENV / "models/qwen.gguf")
    if model != read(BASE / "setup.json")["model"]:
        raise ValueError("Wrong model")
    out.mkdir(parents=True, exist_ok=False)
    emit(out / "setup.json", dict(model=model, baseline=fingerprint(BASE / "calls.jsonl")))
    with (
        local_server(out, slot_dir=out) as server,
        (out / "calls.jsonl").open("x", encoding="utf-8") as log,
    ):
        slot = Slot(*server)

        def ask(kind, prompt, n):
            size = slot.size(prompt)
            if size + 1 > WINDOW:
                raise ValueError("Too long")
            grammar = f"root ::= [1-{n}]"
            data = slot.post(
                "/completion",
                prompt=prompt,
                n_predict=1,
                temperature=0,
                seed=1,
                grammar=grammar,
                cache_prompt=True,
                id_slot=0,
            )
            answer = data["content"].strip()
            if data.get("truncated") or answer not in map(str, range(1, n + 1)):
                raise ValueError("Bad reply")
            print(
                json.dumps(
                    dict(
                        kind=kind,
                        prompt=prompt,
                        n=n,
                        tokens=size,
                        answer=answer,
                        cache=data["timings"]["cache_n"],
                    )
                ),
                file=log,
                flush=True,
            )
            print(
                kind,
                answer,
                prompt.split("You are ")[-1].split("<|")[0][:36]
                if kind == "party"
                else prompt.split("only.\n")[-1].split("<|")[0].splitlines()[int(answer) - 1],
                flush=True,
            )
            return answer

        outcome = expedition(ask, slot.size)
        emit(out / "run.json", outcome)
        (out / "expedition.txt").write_text(journal(outcome["result"]), encoding="utf-8")
        emit(out / "slot.json", slot.snapshot("save", "last-prompt.bin"))
        print(outcome["result"]["won"], outcome["result"]["rounds"], flush=True)
        emit(out / "reverse.json", reverse(outcome["decisions"], ask))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    run(p.parse_args().out)
