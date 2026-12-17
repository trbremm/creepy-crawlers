"""Independent whole-board check of Turing's aligned ring at three sizes."""
import json
import numpy as np

GLYPH = ("..###", ".#..#", "#...#", "#..#.", "###..")


def encode(words):
    batch, n = words.shape
    side = 16*n
    a = np.zeros((batch, side, side), dtype=np.uint8)
    for i in range(4*n):
        active = (words[:, i//4] >> (i%4)) & 1
        for y, row in enumerate(GLYPH):
            for x, c in enumerate(row):
                if c == "#":
                    a[:, (4*i+y) % side, (4*i+x) % side] |= active
    return a


def tick(a):
    rows = a + np.roll(a, 1, 1) + np.roll(a, -1, 1)
    count = rows + np.roll(rows, 1, 2) + np.roll(rows, -1, 2) - a
    return ((count == 3) | ((a == 1) & (count == 2)) |
            ((a == 0) & (count == 6))).astype(np.uint8)


def advance(w):
    return np.roll(w, 1, 1) ^ np.roll(w, -1, 1)


def check(n):
    # Every single-lane pattern, a shared mask, and mixed words.
    lane = ((np.arange(2**n)[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    mixed = np.random.default_rng(251+n).integers(0, 16, (12, n), dtype=np.uint8)
    first_read = advance(lane)
    erased = first_read[first_read[:, 0] != 0].copy()
    erased[:, 0] = 0
    words = np.vstack([lane, lane ^ 13, mixed, erased])
    board = encode(words)
    trace, differences = [], []
    for k in range(4):
        for _ in range(96):
            board = tick(board)
        words = advance(words)
        mismatch = int(np.count_nonzero(board != encode(words)))
        if mismatch:
            raise AssertionError((n, k+1, mismatch))
        differences.append(mismatch)
        trace.append(words[1].tolist())
    out = advance(lane)
    recovered = advance(erased)[:, 0]
    return dict(side=n*16, starts=len(words), cell_mismatches=differences,
                impulse=trace, images_per_lane=len(np.unique(out, axis=0)),
                common_mask_lost=bool(np.array_equal(out, advance(lane ^ 13))),
                pairs_preserved=int(np.sum(np.all((lane ^ lane[:, :1]) ==
                                                  (out ^ out[:, :1]), axis=1))),
                single_lane_starts=len(lane), erasures=len(erased),
                erased_bit_restored=int(recovered.sum()),
                restored_after_three=int(advance(advance(advance(erased)))[:, 0].sum()))


if __name__ == "__main__":
    print(json.dumps({n:check(n) for n in (3, 4, 5)}, indent=2))
