"""One lattice neuron. Run python -m volumes.genome_orient from the repo root."""
from dataclasses import dataclass
from itertools import product

from .genome import pivot


@dataclass(frozen=True)
class Gene:
    stem: int = 1
    reach: int = 1
    polarity: int = 1


@dataclass(frozen=True)
class Cell:
    branches: tuple
    weights: tuple

    @property
    def tips(self):
        return tuple(path[-1] for path in self.branches)

    @property
    def facing(self):
        return {(1, 0): "E", (0, 1): "N", (-1, 0): "W", (0, -1): "S"}[
            self.branches[0][1]]

    def tick(self, field, *, clamp=None):
        # Only the sampler sees the field. Clamping disconnects pose from sampling.
        sites = self.tips if clamp is None else clamp
        values = tuple(field.get(p, 0) for p in sites)
        drive = sum(w*v for w, v in zip(self.weights, values))
        turn = (drive > 0) - (drive < 0)
        paths = tuple(pivot(b, 0, turn) for b in self.branches) if turn else self.branches
        return values, Cell(paths, self.weights)


def grow(g):
    """Bud a common stem, then bend two copies of its extension at the fork."""
    assert g.stem > 0 and g.reach > 0 and g.polarity in (-1, 1)
    bud = tuple((x, 0) for x in range(g.stem + g.reach + 1))
    sides = (1, -1)
    return Cell(tuple(pivot(bud, g.stem, s) for s in sides),
                tuple(g.polarity*s for s in sides))


NE, NW, SW, SE = (1, 1), (-1, 1), (-1, -1), (1, -1)


def check(start):
    assert start.tips == (NE, SE)
    north = start.tick({NE: 1})[1]
    south = start.tick({SE: 1})[1]
    assert north.tips == (NW, NE) and south.tips == (SE, SW)
    west = Cell(tuple(tuple((-x, -y) for x, y in path) for path in start.branches),
                start.weights)
    assert start.tick({NE: 1, SE: 1})[1] == start
    assert grow(Gene(polarity=-1)).tick({NE: 1})[1].facing == "S"
    assert grow(Gene(reach=2)).tick({NE: 1})[1].facing == "E"
    print("NW SW | after NE | after SE | clamped reads")
    for a, b in product(range(2), repeat=2):
        field = {NW: a, SW: b}
        row = []
        for cell, other, expected, swapped in (
                (north, south, (a, 0), (0, b)), (south, north, (0, b), (a, 0))):
            raw, nxt = cell.tick(field)
            assert raw == expected
            assert nxt == (west if any(raw) else cell)
            assert cell.tick(field, clamp=start.tips) == ((0, 0), cell)
            assert cell.tick(field, clamp=other.tips)[0] == swapped
            row.append(f"{raw} {nxt.facing}")
        print(a, b, *row, "(0, 0) both", sep="   ")


def trace(cell, field, steps=6):
    seen = {}
    cycle = None
    for t in range(steps):
        if cell in seen and cycle is None:
            cycle = seen[cell], t - seen[cell]
        seen.setdefault(cell, t)
        raw, nxt = cell.tick(field)
        print(t, cell.facing, cell.tips, raw, "->", nxt.facing)
        cell = nxt
    if cycle:
        print("Transient", cycle[0], "period", cycle[1])


if __name__ == "__main__":
    seed = grow(Gene())
    check(seed)
    scene = {NE: 1, NW: 2, SW: 3}
    print("Fixed field", scene)
    trace(seed, scene)
    print("Silence NW")
    trace(seed, {NE: 1, SW: 3})
