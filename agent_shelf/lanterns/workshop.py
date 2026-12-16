"""Replay the three local coding briefs. Save text only. Review before integration."""
from datetime import datetime
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "dish"))
from words import complete

BRIEFS = {
    "mechanic": """Write strike(board, i) for a ring of lanterns. Return a new
tuple with the lantern at zero-based index i and its two immediate neighbours
flipped (on becomes off and vice versa). The ends touch. Keep all other bits.""",
    "cartographer": """Write draw(board) returning a compact two-line ASCII map.
On the first line show each lit lantern as (*) and each dark one as (.)
joined by hyphens. On the second line center each 1-based number below its
lantern. For (True,False,True,False) return '(*)-(.)-(*)-(.)\\n 1   2   3   4'.""",
    "guide": """Write solve(board) returning a shortest list of zero-based
lantern indices to strike to light every lantern. Use breadth first search,
avoid repeated states, and return None if impossible. A function strike(board, i)
already exists and returns a NEW tuple after flipping i and its two neighbours
with wraparound. Call it, do not implement it. A solved board returns [].""",
}

if __name__ == "__main__":
    folder = HERE / "drafts" / datetime.now().strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    for role, brief in BRIEFS.items():
        system = (f"You are the {role} coding agent for a Python text game. "
                  "Return Python code only for one function, no markdown or tests. "
                  "board is a tuple of 4 to 9 booleans. Use only the standard library. "
                  "No input, printing, external access or side effects.")
        reply = complete(system, brief, limit=350)
        (folder / f"{role}.txt").write_text(reply, encoding="utf-8")
        print(role, reply, flush=True)
