"""Re-enter the Archive with a verified shared history and veteran sheets."""

import argparse
import json
import re
import shutil
from copy import deepcopy
from pathlib import Path

from .dungeon import Archive, Hero
from .dungeon_replay import journal, verify
from .growth import END, ENV, WINDOW, Slot, emit, fingerprint, local_server

HERE = Path(__file__).parent


class Saturated(Exception):
    """A complete decision no longer fits."""


def digest(events):
    """Keep the speakers and actions in order. Drop repeated rules and menus."""
    lines = []
    for e in events:
        s = e.strip()
        if " — " in s:
            who, act = s.split(" — ")
            act = act.split(" weak to")[0].split(" power")[0].split(" everyone")[0]
            lines[-1] += f" {who} {act}."
        elif s.startswith("Power "):
            left, harm = re.findall(r"\d+", s)[-2:]
            lines[-1] += f" Left {left}, harm {harm}."
        elif s.startswith("Recovered "):
            lines[-1] += " " + s.split(".")[0] + "."
        else:
            lines.append(s.split(".")[0] + ".")
    return lines


def history():
    first = verify(HERE / "dungeon_first")
    last = verify(HERE / "dungeon_pilot")
    setup = json.loads((HERE / "dungeon_pilot/setup.json").read_text())
    idx = next(i for i, v in enumerate(first["events"]) if v.startswith("\nDepth 3."))
    if first["events"][:idx] != last["events"][:idx]:
        raise ValueError("Different checkpoint")
    memory = "Our earlier descent, in order:\n" + "\n".join(digest(first["events"]))
    memory += "\nAdvice received before retry: " + setup["lesson"]
    retry = [e.replace(setup["lesson"] + "\n", "") for e in last["events"][idx:]]
    memory += "\nRetry from depth 3:\n" + "\n".join(digest(retry))
    return dict(model=setup["model"], memory=memory, party=last["party"])


class Return(Archive):
    def __init__(self, ask, source):
        super().__init__(ask)
        self.memory = source["memory"]
        self.party = [Hero(**deepcopy(row)) for row in source["party"]]

    def sheets(self):
        for h in self.party:
            h.hp = 12
        self.initial = [deepcopy(vars(h)) for h in self.party]
        # Preserve the speaking rotation after the two original registration turns.
        self.turn = 2
        self.record("New descent after rest. Seals, prisms and salves reset.")

    def begin(self, scene):
        recent = "\n".join(digest(self.events)[-3:])
        order = super().begin(scene)
        context = self.memory + "\nNew descent. Recent events:\n" + recent + "\nNow:\n"
        self.prompt = self.prompt.replace(END, END + "<|im_start|>user\n" + context + END, 1)
        return order


def inherited(previous):
    source = history()
    for i, folder in enumerate(previous, 1):
        result = verify_return(folder, source)
        if not result["won"]:
            raise ValueError("A completed expedition is required")
        source = dict(
            model=source["model"],
            party=result["party"],
            memory=source["memory"] + f"\nReturn {i}:\n" + "\n".join(digest(result["events"])),
        )
    return source


def verify_return(folder, source=None, *, game_type=Return):
    if source is None:
        source = history()
    if json.loads((folder / "setup.json").read_text(encoding="utf-8")) != source:
        raise ValueError("Source changed")
    rows = iter(json.loads(s) for s in (folder / "calls.jsonl").read_text().splitlines())

    def replay(prompt, n):
        row = next(rows)
        if row["prompt"] != prompt or row["grammar"] != f"root ::= [1-{n}]":
            raise ValueError("Retained prompt mismatch")
        return row["answer"]

    outcome = game_type(replay, source).play()
    if next(rows, None) is not None or outcome != json.loads(
        (folder / "result.json").read_text(encoding="utf-8")
    ):
        raise ValueError("Different outcome")
    return outcome


def verify_boundary(folder, previous):
    """Replay through the first pending instruction. Never synthesize its answer."""
    source = inherited(previous)
    if source != json.loads((folder / "setup.json").read_text(encoding="utf-8")):
        raise ValueError("Different ancestry")
    pending = json.loads((folder / "boundary.json").read_text(encoding="utf-8"))
    calls = iter(json.loads(line) for line in (folder / "calls.jsonl").read_text().splitlines())

    def replay(prompt, n):
        row = next(calls, pending)
        if prompt != row["prompt"] or row["grammar"] != f"root ::= [1-{n}]":
            raise ValueError("Decision mismatch")
        if row is pending:
            if row["window"] != WINDOW or row["reply_tokens"] != 1 or row["tokens"] < WINDOW:
                raise ValueError("Decision would fit")
            if (row["events"], row["party"], row["bag"]) != (
                party.events,
                [vars(h) for h in party.party],
                party.bag,
            ):
                raise ValueError("Wrong boundary state")
            raise Saturated
        if row["tokens"] + 1 > WINDOW:
            raise ValueError("A previous decision exceeded the window")
        return row["answer"]

    party = Return(replay, source)
    try:
        party.play()
    except Saturated:
        return pending
    raise ValueError("Expedition finished before the boundary")


def run(out, previous=()):
    source = inherited(previous)
    if fingerprint(ENV / "models/qwen.gguf") != source["model"]:
        raise ValueError("Model changed")
    out.mkdir(parents=True, exist_ok=False)
    emit(out / "setup.json", source)
    if previous:
        prior = previous[-1]
        saved = json.loads((prior / "slot.json").read_text())
        cache_path = prior / "last-prompt.bin"
        if cache_path.stat().st_size != saved["n_written"]:
            raise ValueError("Incomplete snapshot")
        shutil.copyfile(cache_path, out / "prior.bin")
    with (
        local_server(out, slot_dir=out) as server,
        (out / "calls.jsonl").open("x", encoding="utf-8") as log,
    ):
        slot = Slot(*server)
        if previous:
            restored = slot.snapshot("restore", "prior.bin")
            if restored["n_restored"] != saved["n_saved"]:
                raise ValueError("Incomplete cache restoration")
            emit(
                out / "restore.json",
                dict(tokens=restored["n_restored"], sha256=fingerprint(cache_path)),
            )
            (out / "prior.bin").unlink()

        def ask(prompt, n):
            grammar = f"root ::= [1-{n}]"
            size = slot.size(prompt)
            if size + 1 > WINDOW:
                emit(
                    out / "boundary.json",
                    dict(
                        prompt=prompt,
                        grammar=grammar,
                        tokens=size,
                        reply_tokens=1,
                        window=WINDOW,
                        events=game.events,
                        party=[vars(h) for h in game.party],
                        bag=game.bag,
                    ),
                )
                print("Saturated", size, WINDOW, flush=True)
                raise Saturated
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
                raise RuntimeError("History truncated")
            answer = data["content"].strip()
            cache = data["timings"]["cache_n"]
            print(
                json.dumps(
                    dict(prompt=prompt, grammar=grammar, answer=answer, cache=cache, tokens=size)
                ),
                file=log,
                flush=True,
            )
            print(prompt.split("You are ")[-1].split("<|")[0], answer, cache, flush=True)
            return answer

        game = Return(ask, source)
        try:
            result = game.play()
        except Saturated:
            emit(out / "slot.json", slot.snapshot("save", "last-prompt.bin"))
            return False
        emit(out / "result.json", result)
        print(result["won"], result["bag"], flush=True)
        emit(out / "slot.json", slot.snapshot("save", "last-prompt.bin"))
    (out / "expedition.txt").write_text(journal(verify_return(out, source)), encoding="utf-8")
    return True


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--previous",
        type=Path,
        action="append",
        default=[],
        help="Prior return, oldest first. Repeat for each return.",
    )
    args = p.parse_args()
    run(args.out, args.previous)
