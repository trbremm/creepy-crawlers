"""Read the same moving ring from two directions. Python 3.10+."""
import argparse
from itertools import combinations

if __package__:
    from .space_time_loop import N, WORDS, move, reflect, run
else:
    from space_time_loop import N, WORDS, move, reflect, run


def receive(word):
    _, frames = run(word, (0, 1))
    return frames[N][1]


def observe(ring, start, speed, spin):
    """Tap one cell each tick. The trace is for inspection only."""
    first = previous = hit = False
    trace = ''
    for tick in range(N):
        sample = ring[(start + speed*tick) % N]
        trace += sample
        lit = sample == '1'
        if tick == 0:
            first = lit
        hit |= previous and lit
        previous = lit
        ring = move(ring, (0, spin))
    hit |= previous and first
    return trace, int(hit)


def truth(word, distance):
    # Independent spatial reference. No temporal scan.
    lights = [i for i, bit in enumerate(word) if bit == '1']
    return int(any(min(j-i, N-(j-i)) == distance for i,j in combinations(lights, 2)))


def audit():
    # Entries are [total, correct for distance 1, correct for distance 3].
    scores = {}
    seen = {}
    for word in WORDS:
        ring = receive(word)
        assert ring == word
        near, far = truth(word, 1), truth(word, 3)
        balanced = word.count('1') == 2 and near != far
        for start in range(N):
            for spin in (2, 0):
                for speed in (1, -1):
                    trace, out = observe(ring, start, speed, spin)
                    assert (trace, out) == observe(reflect(ring, 0), -start, -speed, -spin)
                    assert trace.count('1') == word.count('1')
                    expected = far if spin == 2 and speed == -1 else near
                    assert out == expected
                    if spin == 2:
                        seen.setdefault((speed, out), set()).add((near, far))
                    for group in ('all', 'balanced') if balanced else ('all',):
                        row = scores.setdefault((group, spin, speed), [0,0,0])
                        row[0] += 1
                        row[1] += out == near
                        row[2] += out == far
    print('group spin speed trials correct-gap-1 correct-gap-3')
    for key, row in scores.items():
        print(*key, *row)
    print('spin 2: speed, detector bit -> possible (gap 1, gap 3) answers')
    for key in sorted(seen):
        print(key, '->', sorted(seen[key]))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('word', nargs='?', default='11000000', choices=WORDS, metavar='BITS')
    p.add_argument('--spin', type=int, default=2)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--audit', action='store_true')
    args = p.parse_args()
    if args.audit:
        audit()
    ring = receive(args.word)
    print('B at tick 8:', ring, 'spin', args.spin, 'head start', args.start)
    for speed in (1, -1):
        trace, out = observe(ring, args.start, speed, args.spin)
        print(f'head {speed:+d}  samples {trace}  detector {out}')
