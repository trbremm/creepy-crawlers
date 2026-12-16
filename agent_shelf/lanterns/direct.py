"""Local coding sessions. Outputs are inert text for inspection."""
from datetime import datetime
import argparse
from workshop import HERE, BRIEFS, complete

ORIGINAL = HERE / "drafts" / "20261212-140428"
JOBS = {
    "walker": """Write only def walk(grid, pos, delta): for a Python game.
grid is a rectangular tuple of strings. '#' is a wall. Everything else is floor.
pos is a (row, column) tuple on floor. delta is a (dr, dc) tuple for one step.
Return the new (row, column) tuple, or the unchanged pos if blocked by a wall
or any edge. No wrapping. No mutation.""",
    "link": """Write only def link(delta, seams): for a Python game.
delta is a tuple (dr, dc) representing a step. Each mirror seam reverses the
horizontal component and preserves the vertical component. Return the resulting
tuple after crossing seams (a nonnegative integer) mirrors in succession.""",
    "twins": """Write only def twins(maps, pair, delta, seams): for a Python game.
maps contains two grids. pair contains two positions. Return a tuple of their two
new positions. The first beetle moves by delta. The second beetle moves by delta
passed through the given number of mirrors. Each acts independently, even if
the other is stuck. Use these functions already provided. Do not define them.
walk(grid, pos, delta) returns one new position or the old position if blocked.
link(delta, seams) returns a delta after passing through the mirrors.""",
}


def original(role):
    return (ORIGINAL / (role + ".txt")).read_text(encoding="utf-8").split(chr(96)*3)[1].removeprefix("python")


def submit(folder, name, system, prompt, limit=350):
    print("Starting", name, flush=True)
    (folder / (name + ".prompt")).write_text(system + "\n\n" + prompt, encoding="utf-8")
    answer = complete(system, prompt, limit)
    (folder / (name + ".txt")).write_text(answer, encoding="utf-8")
    print(name, answer, flush=True)
    return answer


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stages", nargs="+", choices=["review", "transfer", "repair", "retry"])
    args = parser.parse_args()
    folder = HERE / "drafts" / datetime.now().strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    coder = "Write one Python function. Python only. No tests, comments, examples or explanation."
    for stage in args.stages:
        if stage == "transfer":
            for name, prompt in JOBS.items():
                submit(folder, name, coder, prompt, 180)
            continue
        for role, brief in BRIEFS.items():
            prompt = ("board is a tuple of 4 to 9 booleans. " + brief +
                      "\nExisting Python code:\n" + original(role))
            if stage == "review":
                submit(folder, stage + "_" + role,
                       "Independent code reviewer. Identify one concrete failing input and explain the bug in two sentences. No implementation.",
                       prompt, 120)
            else:
                if stage == "repair":
                    from verify import counterexample
                    prompt += "\nFailed check:\n" + counterexample(role)
                submit(folder, stage + "_" + role, coder,
                       prompt + "\nReturn a corrected function.")
