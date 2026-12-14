"""Train only on the ordinary archive and stuck-high. Evaluate frozen plans."""
import json
from itertools import product
from pathlib import Path

from .__main__ import TREE, member, counts, score
from .organ import compile_seed, grow

NORMAL = tuple(sum(member(name, i) << i for i in range(8)) for name in ("ok", "x", "y", "z"))
ARCHIVE = tuple(product(NORMAL, repeat=2))
TRAIN = tuple(product((*NORMAL, 255), repeat=2))
LOW = tuple(product((*NORMAL, 0), repeat=2))


def reply(pair, now, prior):
    left, right = pair
    return 1 ^ ((left >> now ^ right >> prior) & 1)


def observe(pair):
    node, prior, path = TREE, 0, ""
    while node:
        bit = reply(pair, node[0], prior)
        prior, node = node[0], node[1 + bit] if len(node) > 1 else None
        path += str(bit)
    return path, prior


INDEX = {observe(pair)[0]: pair for pair in ARCHIVE}
assert len(INDEX) == 16


def mismatch(pair, suffix):
    path, prior = observe(pair)
    for now in suffix:
        if reply(pair, now, prior) != reply(INDEX[path], now, prior):
            return 1
        prior = now
    return 0


def learn(samples):
    step = compile_seed(json.loads(Path(__file__).with_name("memory.json").read_text()))
    for y, q in samples:
        step(dict(truth=y, reply=q, write=1))
    def read(y, q):
        state = step(dict(truth=y, reply=q, write=0))
        return tuple(state[k] for k in "abcd")
    weights = read(0, 0)
    assert weights == counts(samples) == read(1, 1)
    return weights


def singles():
    for mask in range(256):
        if mask not in (*NORMAL, 255):
            for other in NORMAL:
                yield mask, other
                yield other, mask


def freeze(suffix, train=TRAIN, fee=1):
    samples = [(observe(pair)[0], int(pair not in ARCHIVE), mismatch(pair, suffix))
               for pair in train]
    board = grow()
    pooled = learn([(y, q) for _, y, q in samples])
    local = {key: learn([(y, q) for k, y, q in samples if k == key]) for key in INDEX}
    return pooled, board(pooled, fee), {k: board(w, fee) for k, w in local.items()}


def run():
    suffix = (2, 2)
    weights, shared, local = freeze(suffix)
    ordinary = freeze(suffix, ARCHIVE)[1]
    print("frozen", weights, shared)
    print("population  cases faults missed ordinary local pooled flipped invert always")
    for title, worlds in [("low", LOW), ("single", tuple(singles()))]:
        assert set(worlds).intersection(TRAIN) <= set(ARCHIVE)
        rows = [(observe(p)[0], int(p not in ARCHIVE), mismatch(p, suffix)) for p in worlds]
        def loss(plan, flip=0):
            return sum(score(plan(k), [(y, q ^ flip)], 1) for k, y, q in rows)
        print(title, len(rows), sum(y for _, y, _ in rows), sum(y and not q for _, y, q in rows),
              loss(lambda k: ordinary), loss(local.get), loss(lambda k: shared),
              loss(lambda k: shared, 1), loss(lambda k: dict(choice=1)),
              loss(lambda k: dict(choice=3, low=0, high=1)))


if __name__ == "__main__":
    run()
