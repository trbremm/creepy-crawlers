"""Count paths on a spatial torus with a time seam. Try --size 5 --ticks 3."""
import argparse
import numpy as np


def probe(n, ticks):
    # Rows are launches. Each row is a whole spatial slice of path counts.
    sites = np.arange(n**3).reshape((n,) * 3)
    x = np.arange(n)
    start = np.eye(n**3, dtype=np.int64).reshape((-1, n, n, n))

    def evolve(field):
        for _ in range(ticks):
            field = sum(np.roll(field, sign, axis)
                        for axis in (1, 2, 3) for sign in (-1, 1))
        return field

    def mirror(a):
        return (a - x) % n

    def join(field, a):
        # Reflection is its own inverse. Only the endpoint moves.
        return field if a is None else field[:, mirror(a)]

    def matrix(field):
        return field.reshape(n**3, n**3)

    def reframe(field, order):
        ids = sites[order].ravel()
        return matrix(field)[np.ix_(ids, ids)]

    free = evolve(start)
    twice = evolve(free)
    print(f"\n{n}^3 launches, {ticks} steps/lap, {6**ticks} paths/launch")
    print("seam       same-site counts by launch x     changed rows vs straight")
    for a in (None, 0, 1):
        field = join(free, a)
        counts = matrix(field).diagonal().reshape(sites.shape)
        assert np.all(counts == counts[:, :1, :1])
        assert np.all(matrix(field).sum(axis=1) == 6**ticks)
        changed = np.count_nonzero(np.any(matrix(field) != matrix(free), axis=1))
        name = "straight" if a is None else f"x -> {a}-x"
        print(f"{name:10} {str(counts[:, 0, 0].tolist()):30} {changed}/{n**3}")
        if a is not None:
            # Translating both ports by one translates the mirror by one.
            assert np.array_equal(reframe(join(free, a+2), (x+1) % n), matrix(field))
            assert np.array_equal(reframe(join(free, -a), mirror(0)), matrix(field))
            assert np.array_equal(join(evolve(field), a), twice)

    print("Launch (1,0,0), counts along (x,0,0) after one lap")
    for a in (None, 0, 1):
        print(join(free, a)[sites[1, 0, 0], :, 0, 0].tolist())
    print("Translation, side swap and two-lap fields match for both mirrors.")
    print(f"Two-lap return {matrix(twice)[0, 0]}/{6**(2*ticks)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, choices=range(3, 10), default=6)
    parser.add_argument("--ticks", type=int, nargs="+", choices=range(1, 13), default=[3, 2])
    args = parser.parse_args()
    for duration in args.ticks:
        probe(args.size, duration)
