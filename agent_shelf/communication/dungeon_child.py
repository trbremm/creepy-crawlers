"""Branch the halted fourth return at Mira's vote. Keep Fen's completed action."""

import argparse
import json
import shutil
from collections import deque
from pathlib import Path

from .dungeon_replay import journal
from .dungeon_return import HERE, Return, digest, verify_boundary, verify_return
from .growth import ASK, ENV, WINDOW, Slot, clean, emit, fingerprint, local_server

PARENT = HERE / "dungeon_return_04"
ANCESTORS = [HERE / f"dungeon_return_{name}" for name in ("pilot", "02", "03")]
HANDOFF = (
    "Mira, write a field note for your successors before the vote. In two short sentences, preserve what worked and a mistake to avoid from your journeys. This is a written dispatch.\n<|im_end|>\n"
    + ASK
    + "We"
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def parent():
    pending = verify_boundary(PARENT, ANCESTORS)
    source = read(PARENT / "setup.json")
    fen = read(PARENT / "calls.jsonl")
    if len(pending["events"]) != 3 or "You are Mira." not in pending["prompt"]:
        raise ValueError("Unexpected checkpoint")
    return pending, source, fen


def distill(folder, cache, source, fen):
    saved = read(PARENT / "slot.json")
    path = cache / "last-prompt.bin"
    if (
        path.stat().st_size != saved["n_written"]
        or read(cache / "setup.json") != source
        or read(cache / "calls.jsonl") != fen
    ):
        raise ValueError("Different checkpoint")
    prompt = fen["prompt"].split("\nNew descent. Recent events:")[0] + "\n" + HANDOFF
    limit = 80
    with local_server(folder, slot_dir=folder) as server:
        slot = Slot(*server)
        shutil.copyfile(path, folder / "parent.bin")
        count = slot.snapshot("restore", "parent.bin")["n_restored"]
        (folder / "parent.bin").unlink()
        if count != saved["n_saved"]:
            raise ValueError("Restore failed")
        size = slot.size(prompt)
        if size + limit > WINDOW:
            raise ValueError("Note request exceeds window")
        data = slot.generate(prompt, limit)
        text = clean("We" + data["text"])
        result = dict(
            model=source["model"],
            snapshot=fingerprint(path),
            restored=count,
            prompt=prompt,
            tokens=size,
            limit=limit,
            completion=data,
            note=text,
            note_tokens=slot.size(text),
            history_tokens=slot.size(source["memory"]),
        )
        emit(folder / "handoff.json", result)
        print(text, data["timings"]["cache_n"], result["note_tokens"], flush=True)
        return text


class Ring:
    """Keep the newest complete event records within the inherited memory budget."""

    def __init__(self, budget, size):
        self.budget = budget
        self.size = size
        self.records = deque()
        self.trace = []

    def push(self, line):
        self.records.append(line)
        costs = []
        while self.records:
            costs.append(self.size(self.text()))
            if costs[-1] <= self.budget:
                break
            self.records.popleft()
        self.trace.append(dict(line=line, costs=costs, retained=self.text()))

    def text(self):
        return "\n".join(self.records)


class Rolling(Return):
    def __init__(self, ask, source, ring):
        super().__init__(ask, source)
        self.ring = ring
        self.cursor = 0

    def begin(self, scene):
        # Move a record into the ring when it leaves the shared recent-events panel.
        old = digest(self.events)[:-3]
        for line in old[self.cursor :]:
            self.ring.push(line)
        self.cursor = len(old)
        self.memory = self.ring.text()
        return super().begin(scene)


def seed_ring(source, budget, size):
    ring = Ring(budget, size)
    for line in source["memory"].splitlines():
        ring.push(line)
    return ring


def check_ring(folder, source, size):
    saved = read(folder / "ring.json")
    ring = seed_ring(source, saved["budget"], size)
    child = dict(source, memory=ring.text())
    outcome = verify_return(folder, child, game_type=lambda ask, setup: Rolling(ask, setup, ring))
    if saved["trace"] != ring.trace:
        raise ValueError("Evictions differ")
    return outcome


def play(folder, source, fen, pending, note, budget=None):
    folder.mkdir()
    with (
        local_server(folder, slot_dir=folder) as server,
        (folder / "calls.jsonl").open("x", encoding="utf-8") as log,
    ):
        slot = Slot(*server)
        if budget is not None:
            ring = seed_ring(source, budget, slot.size)
            note = ring.text()
        child = dict(source, memory=note)
        emit(folder / "setup.json", child)
        index = 0

        def ask(prompt, n):
            nonlocal index
            grammar = f"root ::= [1-{n}]"
            size = slot.size(prompt)
            if size + 1 > WINDOW:
                raise ValueError("Decision exceeds window")
            if index < 2:
                old = fen if index == 0 else pending
                if (
                    prompt != old["prompt"].replace(source["memory"], note, 1)
                    or grammar != old["grammar"]
                ):
                    raise ValueError("Checkpoint changed")
            if index == 0:
                answer = fen["answer"]
                cache = None
            else:
                data = slot.post(
                    "/completion",
                    prompt=prompt,
                    n_predict=1,
                    temperature=0,
                    seed=1,
                    cache_prompt=True,
                    id_slot=0,
                    grammar=grammar,
                )
                if data.get("truncated"):
                    raise RuntimeError("Truncated")
                answer = data["content"].strip()
                cache = data["timings"]["cache_n"]
            print(
                json.dumps(
                    dict(
                        prompt=prompt,
                        grammar=grammar,
                        answer=answer,
                        cache=cache,
                        tokens=size,
                        replayed=index == 0,
                    )
                ),
                file=log,
                flush=True,
            )
            print(
                folder.name,
                index,
                prompt.split("You are ")[-1].split("<|")[0],
                answer,
                size,
                flush=True,
            )
            index += 1
            return answer

        game = Return(ask, child) if budget is None else Rolling(ask, child, ring)
        result = game.play()
        emit(folder / "result.json", result)
        emit(folder / "slot.json", slot.snapshot("save", "last-prompt.bin"))
        if budget is not None:
            emit(folder / "ring.json", dict(budget=budget, trace=ring.trace))
            verified = check_ring(folder, source, slot.size)
        else:
            verified = verify_return(folder, child)
    (folder / "expedition.txt").write_text(journal(verified), encoding="utf-8")
    print(folder.name, result["won"], result["rounds"], result["party"][0]["hp"], flush=True)


def run(out, cache, ring_only=False):
    pending, source, fen = parent()
    if fingerprint(ENV / "models/qwen.gguf") != source["model"]:
        raise ValueError("Different model")
    if not ring_only:
        out.mkdir(parents=True, exist_ok=False)
        note = distill(out, cache, source, fen)
        for name, memory in (("child", note), ("blank", "")):
            play(out / name, source, fen, pending, memory)
    play(out / "ring", source, fen, pending, None, read(out / "handoff.json")["note_tokens"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--cache", type=Path, default=Path("spawn/local/archive-return-04"))
    p.add_argument("--ring-only", action="store_true")
    args = p.parse_args()
    run(args.out, args.cache, args.ring_only)
