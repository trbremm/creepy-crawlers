"""Fixed taps on rings whose only transport is from left to right."""
from itertools import product


def tap(ring, interval, moving=True):
    samples = []
    for tick in range(8 * interval):
        if tick % interval == 0:
            samples.append(ring[0])
        if moving:
            ring = ring[-1:] + ring[:-1]
    return samples


def pair(w, d):
    return any(x and w[(i+d) % 8] for i,x in enumerate(w))


def wave(p):
    return [abs((i-p+4) % 8 - 4) for i in range(8)]


def arrival(p):
    samples = tap(wave(p), 1)
    return samples.index(max(samples))


if __name__ == '__main__':
    words = list(product(range(2),repeat=8))
    for moving in [False, True]:
        for d in [1,3]:
            hits = sum(pair(tap(w,d,moving),1)==pair(w,d) for w in words)
            print('moving',moving,'interval',d,'correct',hits,'/ 256')
            if moving:
                assert hits == 256
    hits = sum((arrival(p)-arrival(p+m))%8 == m for p,m in product(range(8),repeat=2))
    print('shared moving phases recovered', hits,'/ 64')
    assert hits == 64
