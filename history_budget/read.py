"""Three reads per round. Only the scheduler can deliver a paid response."""
import json
from pathlib import Path


def load():
    table = json.loads(Path(__file__).with_name("table.json").read_text())
    update = {(tuple(c), f): j for c, f, j in table["update"]}
    act = {(j, reply, pulse): (a, tuple(dest)) for j, reply, pulse, a, dest in table["act"]}

    def turn(state, feedback, ask, pulse):
        j = update[state, -1 if feedback is None else feedback]
        buy = table["buy"][j]
        answer = ask() if buy else None
        door, dest = act[j, answer, pulse()]
        return dest, buy, door

    return tuple(table["start"]), turn
