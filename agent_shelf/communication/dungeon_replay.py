"""Check the exact shared prompts against the saved choices and print the expedition."""

import argparse
import json
from pathlib import Path

from .dungeon import ARTS, CREW, Archive


def verify(folder):
    calls = iter(
        json.loads(line)
        for line in (folder / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    )

    def replay(prompt, n):
        row = next(calls)
        params = row["params"]
        if params["prompt"] != prompt or params["grammar"] != f"root ::= [1-{n}]":
            raise ValueError("Party transcript diverged")
        return row["answer"]

    setup = json.loads((folder / "setup.json").read_text())
    outcome = Archive(replay, setup.get("lesson", "")).play()
    if next(calls, None) is not None or outcome != json.loads(
        (folder / "result.json").read_text(encoding="utf-8")
    ):
        raise ValueError("Outcome mismatch")
    return outcome


def journal(outcome):
    lines = ["THE DROWNED ARCHIVE   /   Flint Quay", ""]
    for origin, start, end in zip(CREW, outcome["initial"], outcome["party"], strict=True):
        lines.extend(
            [
                origin.upper(),
                f"{end['trade']}   |   {end['charm']}   |   Level {end['level']}   |   {end['xp']} XP   |   {end['hp']}/12 HP",
            ]
        )
        for art, x, y in zip(ARTS, start["arts"], end["arts"], strict=True):
            lines.append(f"  {art:<6} {x} -> {y}   " + "#" * y)
        for level, art in enumerate(end["upgrades"], 2):
            lines.append(f"  Level {level}   +2 {art}")
        lines.append("")
    lines.append("PARTY BAG   /   " + "   /   ".join(outcome["bag"]))
    lines.append(
        f"{outcome['rounds']} rounds   /   " + ("Cleared" if outcome["won"] else "Incomplete")
    )
    lines.append("\nEXPEDITION LOG")
    lines.extend(outcome["events"])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    print(journal(verify(parser.parse_args().folder)))
