"""Grow and select a speaking pulse ring. Run with python -m volumes.grow_hello."""
from pathlib import Path
from random import Random
import string
import subprocess
import sys
import tempfile

from . import genome


def grow(length):
    record, _, artifact = genome.variant(genome.gene(f"Flash every {length} ticks"), "plain")
    shape = tuple((i, 0) for i in range(length))
    for pivot, turn in record["winner"]["moves"]:
        shape = genome.pivot(shape, pivot, turn)
    program = artifact["payload"]["cases"][0]["program"]
    # Store in page order, so the wiring must supply the order of speech.
    order = sorted(range(length), key=lambda i: shape[i][::-1])
    slots = [program["names"].index(f"root/c{i}") for i in order]
    runner = genome.engine.Runner.from_program(program)
    route = []
    for t in range(length):
        runner.step([(program["inputs"]["open"][0], False)])
        state = runner.states[t % program["depth"]]
        active = [i for i, slot in enumerate(slots) if state[slot]]
        assert len(active) == 1
        route.append(active[0])
    assert len(set(route)) == length
    # Lower the plain compiler's unit-delay copies with its open input held low.
    incoming = {}
    for dest, op, args in program["steps"]:
        if op == "select":
            assert args[:2] == [[program["inputs"]["open"][0], 0, False], [-1, 0, "0"]]
            source = args[2]
        else:
            assert op == "add" and args[1] == [-1, 0, "0"]
            source = args[0]
        slot, delay, initial = source
        assert delay == 1 and int(initial) == int(slots.index(dest) == route[0])
        incoming[slots.index(dest)] = slots.index(slot)
    return [shape[i] for i in order], incoming, route


def select_voice(route, score):
    rng = Random(11)
    alphabet = string.ascii_lowercase + " \n"
    voice = rng.choices(alphabet, k=len(route))
    def speak():
        return "".join(voice[i] for i in route)
    best = score(speak())
    print(0, best, repr(speak()))
    for trial in range(1, 10001):
        i = rng.randrange(len(route))
        old = voice[i]
        voice[i] = rng.choice(alphabet)
        points = score(speak())
        if points > best:
            best = points
            print(trial, best, repr(speak()))
        else:
            voice[i] = old
        if best == len(route):
            return voice
    raise RuntimeError("Search exhausted")


def emit(shape, incoming, start, voice):
    rows = "".join(f"    ({incoming[i]:2}, {ch!r}),  # {pos}\n"
                   for i, (pos, ch) in enumerate(zip(shape, voice)))
    return f'''"""A speaking ring grown by volumes.grow_hello. Each cell hears one neighbour."""
import sys

# Each row holds the incoming cell number and the sound made on activation.
# The comments give the folded coordinates. Cell numbers start at zero.
CELLS = (
{rows})
SEED = {start}


def speak(laps=1, start=SEED, cut=None, cells=CELLS):
    """Launch a pulse. Set cut to a receiving cell to disconnect its input."""
    active = [i == start for i in range(len(cells))]
    for _ in range(laps * len(cells)):
        for on, (_, sound) in zip(active, cells):
            if on:
                yield sound
        active = [i != cut and active[source]
                  for i, (source, _) in enumerate(cells)]


if __name__ == "__main__":
    sys.stdout.buffer.write("".join(speak()).encode("ascii"))
'''


def main():
    target = "hello world\n"
    shape, incoming, route = grow(len(target))
    voice = select_voice(route, lambda s: sum(a == b for a, b in zip(s, target)))
    source = emit(shape, incoming, route[0], voice)
    assert target.strip() not in source
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "hello.py"
        path.write_text(source, encoding="ascii")
        assert subprocess.check_output([sys.executable, "-I", str(path)], cwd=folder) == target.encode()
    ns = {"__name__": "ring"}
    exec(compile(source, "hello.py", "exec"), ns)
    def check(expected, **options):
        result = "".join(ns["speak"](**options))
        print(repr(result))
        assert result == expected
    check(target * 2, laps=2)
    check(target, laps=2, cut=route[0])
    check(target[3:] + target[:3], start=route[3])
    cells = list(ns["CELLS"])
    i = route[0]
    cells[i] = (cells[i][0], "j")
    check(("j" + target[1:]) * 2, laps=2, cells=cells)
    Path(__file__).with_name("hello.py").write_text(source, encoding="ascii")


if __name__ == "__main__":
    main()
