"""Two independent signs on one ideal delayed channel. Run with --delay 0 to remove travel time."""
import argparse
from itertools import product
from math import sqrt, isclose

SIGNS = list(product((-1, 1), repeat=2))
SHAPES = {
    'separate': ((sqrt(50), 0), (0, sqrt(50))),
    'identical': ((5, 5), (5, 5)),
    'overlap': ((5, 5), (5, -5)),
    'rotated': ((1, 7), (7, -1)),
}


def energy(trace):
    return sum(v*v for v in trace)


def receive(a, b, shapes, delay):
    # A FIFO initially containing silence. The detector sees only its output.
    wire = [0] * delay
    out = []
    for x, y in list(zip(*shapes)) + [(0, 0)] * delay:
        wire.append(a*x + b*y)
        out.append(wire.pop(0))
    return tuple(out)


def audit(delay):
    print('delay', delay, 'ticks. counts out of four messages')
    print('shape       prior first second both sum intensity-trace total-energy')
    for name, shapes in SHAPES.items():
        assert all(isclose(energy(p), 50) for p in shapes)
        traces = {s: receive(*s, shapes, delay) for s in SIGNS}
        pairs = [t[delay:] for t in traces.values()]
        observations = [set(t[:delay] for t in traces.values()),
                        {x for x,y in pairs}, {y for x,y in pairs}, set(pairs),
                        set(map(sum, pairs)), {(x*x,y*y) for x,y in pairs},
                        {round(energy(t), 8) for t in pairs}]
        print(f'{name:11}', *(len(values) for values in observations))
        for (a,b), (x,y) in zip(SIGNS, pairs):
            print(f'  {a:+d} {b:+d} -> {x:+7.3f} {y:+7.3f}    squared sum {energy((x,y)):g}')
            if name != 'identical':
                assert isclose(energy((x,y)), 100)
                recovered = tuple(round((x*u+y*v)/50) for u,v in shapes)
                assert recovered == (a,b)
        assert observations[0] == {(0,)*delay}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--delay', type=int, default=3, choices=range(65))
    audit(parser.parse_args().delay)
