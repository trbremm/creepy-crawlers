"""Post-hoc one-round comparisons with named protection and ordinary eviction."""

import json
from pathlib import Path

from .dungeon_child import read
from .dungeon_keep_check import calls, counterfactual
from .dungeon_protect import Protected
from .growth import ENV, WINDOW, Slot, fingerprint, local_server


def probe(folder, named, act, size, room):
    log = iter(calls(folder / "names.jsonl"))

    def reuse(prompt, grammar, limit):
        row = next(log)
        if (row["prompt"], row["grammar"], row["limit"]) != (prompt, grammar, limit):
            raise ValueError("Named choice mismatch")
        return row["answer"]

    class EndRound(Exception):
        pass

    actions = []

    def decide(prompt, n):
        if len(actions) == 3:
            raise EndRound
        answer = act(prompt, n)
        actions.append(answer)
        return answer

    options = dict(ring_type=lambda b, s: Protected(b, s, reuse)) if named else {}
    try:
        counterfactual(folder, decide, size, room=room, **options)
    except EndRound:
        return actions
    raise ValueError("Missing probe")


def run(folder,room):
    if fingerprint(ENV / "models/qwen.gguf") != read(folder / "setup.json")["model"]:
        raise ValueError("Different model")
    with (
        local_server(folder) as server,
        (folder / {"Salt colossus":"probe.jsonl","Stone lung":"lung.jsonl"}[room]).open("x", encoding="utf-8") as log,
    ):
        slot = Slot(*server)
        for named in [False, True]:

            def act(prompt, n):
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
                print(
                    json.dumps(dict(named=named, prompt=prompt, n=n, answer=answer)),
                    file=log,
                    flush=True,
                )
                return answer

            print(named, probe(folder, named, act, slot.size,room), flush=True)


if __name__ == "__main__":
    import sys

    run(Path(sys.argv[1]),sys.argv[2])
