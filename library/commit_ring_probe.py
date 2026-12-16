"""Replay a shelf bit at the antenna commit port and screen it in the wood arena."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import itertools
import json
from pathlib import Path
import sys

import numpy as np
import torch

import antscan as A
import density as DN

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'memory'))
import bitschool

PART = 'bit_ring_b4_s2'
SETTLE = 5
N = 4
ARMS = ('hand', 'delayed', 'ring', 'immediate')


def build_ring(density, placement):
    part = A.lib.load(PART)
    return DN.DenseStrip([None] + [part] * N, density, True,
                         np.random.default_rng(81400 + placement), loop=True)


class Commit:
    """Keep the contact gate and onset encoder. Only the ring stores the turn."""

    def __init__(self, mode):
        self.mode = mode
        self.age = 0
        self.write_pending = 0.0
        self.d = 0.0
        if mode == 'ring':
            self.ring = build_ring(1, 0)
            self.state = self.ring.zeros(2)

    @torch.no_grad()
    def step(self, field):
        side, held = field.reshape(2).tolist()
        active = held >= 0.04
        self.age = self.age + 1 if active else 0
        sign = 1.0 if side >= 0 else -1.0
        if self.mode == 'ring':
            write = sign if self.age == 1 else self.write_pending if self.age == 2 else 0.0
            self.write_pending = write if self.age == 1 else 0.0
            f = torch.tensor([[[write, 0.0]], [[-write, 0.0]]])
            self.state, arrows = self.ring.step(self.state, f)
            bit = float(0.5 * (arrows[0, 1:, 0] - arrows[1, 1:, 0]).mean())
            self.d = float(np.sign(bit)) if self.age > SETTLE and abs(bit) > 0.25 else 0.0
        elif self.mode == 'delayed':
            if self.age == 1:
                self.d = sign
            return self.d * min(1.0, 0.3 + 1.4 * held) if self.age > SETTLE else 0.0
        else:
            self.d = sign if active else 0.0
        return self.d * min(1.0, 0.3 + 1.4 * held)


def histories():
    rng = np.random.default_rng(83029)
    episodes = []
    for _ in range(24):
        onset = int(rng.integers(8, 24))
        end = onset + int(rng.integers(18, 220))
        second = end + int(rng.integers(1, 12))
        episodes.append((onset, end, second, second + int(rng.integers(18, 45))))
    return episodes


@torch.no_grad()
def isolated():
    episodes = histories()
    one_side = torch.zeros(len(episodes), 320)
    for row, (onset, _, second, _) in zip(one_side, episodes):
        row[onset] = 1
        row[second] = -1
    # One reflection swaps the signs. The two-seam arm is the first input again.
    cues = torch.cat([one_side, -one_side])
    results = []
    for density, placement, width in itertools.product((0.5, 1, 2, 3), range(3), (1, 2)):
        writes = cues.clone()
        if width == 2:
            writes[:, 1:] += cues[:, :-1]
        ring = build_ring(density, placement)
        out = bitschool.run(ring, writes, N).mean(dim=2)
        mirror_error = float((out[:len(episodes)] + out[len(episodes):]).abs().max())
        assert mirror_error < 1e-6
        # Check both physical feeler arrangements through the board's oriented join.
        pair = np.array([[0.3, 0.6], [-0.1, 0.4]])
        flipped = pair[::-1] * [-1, 1]
        expected = A.board_in(pair) * [-1, 1]
        np.testing.assert_array_equal(A.board_in(flipped), expected)
        np.testing.assert_array_equal(A.board_in(flipped[::-1] * [-1, 1]), A.board_in(pair))
        good, early_opposites, release = 0, 0, 0
        for index, signal in enumerate(out):
            onset, end, second, finish = episodes[index % len(episodes)]
            sign = 1 if index < len(episodes) else -1
            for start, stop, want in ((onset, end, sign), (second, finish, -sign)):
                early_opposites += int((signal[start:start + SETTLE] * want < -0.25).sum())
                good += int(bool((signal[start + SETTLE:stop] * want > 0.25).all()))
            active = torch.zeros_like(signal, dtype=torch.bool)
            active[onset + SETTLE:end] = active[second + SETTLE:finish] = True
            gated = torch.where(active, signal, 0.)
            release += int((gated[end:second] != 0).sum() + (gated[finish:] != 0).sum())
        results.append(dict(density=density, placement=placement, width=width, good=good,
                            bouts=4 * len(episodes), early_opposites=early_opposites,
                            release_errors=release, mirror_error=mirror_error))
    return results


def live_port_fixture():
    # Exercise the actual adapter with late, opposite touches and a fresh onset.
    commands = []
    for sign in (-1.0, 1.0):
        latch = Commit('ring')
        episodes = [(0.0, 0.0)] * 8 + [(sign, 0.6)] + [(-sign, 0.5)] * 30
        episodes += [(0.0, 0.0)] * 3 + [(-sign, 0.6)] + [(sign, 0.5)] * 30
        commands.append(np.array([latch.step(torch.tensor(pair)) for pair in episodes]))
    np.testing.assert_array_equal(commands[0], -commands[1])
    assert np.all(commands[1][:8] == 0) and np.all(commands[1][39:42] == 0)
    return commands[1].tolist()


def run_arm(arm):
    arena = A._libarena()
    rows = []
    for seed, world in itertools.product((1, 2, 3), (948221, 948237, 948259)):
        rng = np.random.default_rng(948100 + seed)
        spec = A.CP.random_spec(4, rng, arena.pools('C', rng), arena.PIECE, arena.CLOCK_N)

        def board():
            commit = 'hand' if arm == 'hand' else Commit(arm)
            return A.Board(commit, f'override_avg_s{seed}', f'hold_d97_avg_s{seed}'), True

        row = A.day_wood(A.CP.Brain(spec), 4, world, board, track=(seed == 2 and world == 948221))
        rows.append(dict(seed=seed, world=world, **row))
        print(f'{arm} {seed} {world}: {row["eaten"]} food, {row["stuck"]:.3f} stuck', flush=True)
    return arm, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('provide a new output path')
    fixture = live_port_fixture()
    port = isolated()
    for width in (1, 2):
        print(f'width {width}:', [(row['density'], row['good']) for row in port if row['width'] == width], flush=True)
    with ProcessPoolExecutor(max_workers=4) as workers:
        live = dict(workers.map(run_arm, ARMS))
    summary = {arm: {k: float(np.mean([row[k] for row in rows])) for k in ('eaten', 'stuck')}
               for arm, rows in live.items()}
    print(summary)
    with args.output.open('x', encoding='utf-8') as file:
        json.dump(dict(port=port, fixture=fixture, live=live, summary=summary),
                  file, separators=(',', ':'), allow_nan=False)


if __name__ == '__main__':
    main()
