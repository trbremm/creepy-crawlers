"""Run with the path to docs/grammar/memory.js at 1ccb076a as sole argument."""
import json
from pathlib import Path
import subprocess
import sys

from volumes.calculus import Vertex, graph, witness
from .stop_transfer import DRIVER

SYMBOLS = tuple("LFQRAS|.")


def step(state, event):
    if event == "|":
        return "", 0
    prefix = state + event
    return (prefix if prefix in ("L", "LF", "R", "RA") else "-",
            int(prefix in ("LFQ", "RAS")))


def experiment(path):
    v = Vertex(SYMBOLS, (0, 1), "", step, "fork")
    edges = graph(v)
    ids = {s: i for i, s in enumerate(edges)}
    rows = [[[y, ids[t]] for y, t in moves.values()] for moves in edges.values()]

    def trial(word):
        data = json.dumps(dict(rows=rows, extra=[SYMBOLS.index(x) for x in word]))
        fit = json.loads(subprocess.check_output(
            ["node", "-e", DRIVER, str(Path(path).resolve())], input=data, text=True))

        def move(s, x):
            y, t = fit["table"][s*len(SYMBOLS)+SYMBOLS.index(x)]
            return t, y

        diff = witness(v, Vertex(SYMBOLS, (0, 1), 0, move, "candidate"))
        return dict(seed=word, states=fit["states"], queries=fit["queries"],
                    ticks=fit["ticks"], diff="".join(diff) if diff else None)

    runs = []
    word = ""
    for _ in range(4):
        runs.append(trial(word))
        word = runs[-1]["diff"]
        if not word:
            break
    return dict(edges=len(rows)*len(SYMBOLS), latest=runs,
                comparisons=[trial(w) for w in ("LFQ.RAS", "LFQ|RAS", "LF.RA", "LF|RA", "RA|LF")])


if __name__ == "__main__":
    print(json.dumps(experiment(sys.argv[1]), indent=2))
