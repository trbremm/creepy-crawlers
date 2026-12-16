"""Reconstruct every crossing, dispatch and outcome from model replies alone."""

import argparse
import json
import re
from dataclasses import asdict
from pathlib import Path

from .tide import CREW, END, ISLES, Coast, user


def replay(folder):
    def read(name):
        return json.loads((folder / name).read_text(encoding="utf-8"))

    coast = Coast()
    notes = [""] * 3
    last = ""
    rows = iter(
        json.loads(v) for v in (folder / "log.jsonl").read_text(encoding="utf-8").splitlines()
    )
    lines = []
    handoffs = []

    def read_call(t, who, suffix):
        row = next(rows)
        prompt = row["params"]["prompt"]
        if (row["t"], row["who"]) != (t, who) or not prompt.endswith(suffix):
            raise ValueError(f"History mismatch at {t}")
        if re.search(r"\b(rpg|game|player|score|simulation|roleplay)\b", prompt, re.I):
            raise ValueError(f"Explicit framing at {t}")
        return row["reply"], prompt

    for t in range(read("setup.json")["steps"]):
        who = t // 4 % 3
        if t % 4 == 0:
            lines.append(f"\nWatch {t // 4 + 1} | {CREW[who]}")
            prompt = f"Your last note: {notes[who]}\nIncoming dispatch: {last}" + END
        scene, items = coast.observe(t)
        reply, prompt = read_call(t, who, prompt + user(scene))
        if reply not in map(str, range(1, len(items) + 1)):
            raise ValueError("Invalid choice")
        label = items[int(reply) - 1]
        here = coast.name(coast.place)
        if t and t % 4 == 0:
            order = re.fullmatch(r"(\d+)\s+(.+)", last.strip())
            if order:
                options = [s.removesuffix(" (visited)") for s in items]
                request = order[2].removesuffix(" (visited)")
                status = (
                    "unavailable"
                    if request not in options
                    else ("followed" if request == options[int(reply) - 1] else "different")
                )
                handoffs.append(status)
                lines.append(f"    Previous request | {status} by wording")
        coast.act(label)
        lines.append(f"{t + 1:2}  {here:<20} {label}")
        prompt += reply + END
        if t % 4 == 3:
            last, _ = read_call(
                t,
                who,
                prompt
                + user(
                    coast.event
                    + " Write a single brief practical dispatch for the next watch. Mention unfinished work."
                ),
            )
            notes[who] = last
            lines.append(f"    Dispatch | {last}")
    if next(rows, None) is not None or read("state.json") != dict(
        step=t + 1, world=asdict(coast), notes=notes
    ):
        raise ValueError("Final state mismatch")
    lines.append(
        f"\nLast report from {coast.name(coast.place)}. {len(coast.seen)} distinct locations observed."
    )
    lines.append(
        "Numbered dispatches checked against the next action by exact wording, ignoring visited markers"
    )
    lines.extend(f"{k}: {handoffs.count(k)}" for k in ("followed", "different", "unavailable"))
    lines.extend(
        f"{isle}: " + ", ".join(v.split("/")[1] for v in coast.done if v.startswith(f"{i}/"))
        for i, isle in enumerate(ISLES)
        if any(v.startswith(f"{i}/") for v in coast.done)
    )
    return "\n".join(lines)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    print(replay(p.parse_args().folder))
