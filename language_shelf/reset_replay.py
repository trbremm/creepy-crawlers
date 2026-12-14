"""Run or check the exported reset-free tables without the grammar learner."""
import json
from pathlib import Path
import sys

from volumes.calculus import Vertex, fold, graph, witness
from volumes.history import load_table
from .reset_lessons import SYMBOLS, step
from .stop_repair import teacher


def replay(words):
    audit = json.loads(Path(__file__).with_name("reset_audit.json").read_text())
    fork = Vertex(tuple(x for x in SYMBOLS if x != "|"), (0, 1), "", step, "fork")
    for v in (fork, teacher()):
        row = audit[v.label]["trim"]
        table = load_table(row["table"])
        if table.inputs != v.inputs or "|" in table.inputs:
            raise ValueError("Training port leaked")
        difference = witness(v, table)
        if difference is not None:
            raise ValueError(difference)
        print(v.label, len(graph(table)), "states, direct minimum",
              len(graph(fold(v, "direct").vertex)), "verified")
        for word in words:
            if set(word).issubset(v.inputs):
                print(word, *table.run(word))


if __name__ == "__main__":
    replay(sys.argv[1:] or ["LFQ", "RAS", "LF.RAS", "FSH", "GHAS"])
