"""python -m erasure.fatigue.confirm hand (repeat for dial)."""
import json
import os
import sys
import numpy as np
from .live import HERE, ch
from unittest.mock import patch


class Lanes:
    def __init__(self, candidate, n):
        self.player = candidate
        self.teacher = ch.Latch(n)
        self.n = n
        self.errors = 0
        self.cut_ticks = 0

    def step(self, f):
        h = self.teacher.step(f[:self.n])
        with patch.object(ch, 'Latch', side_effect=AssertionError):
            player = self.player.step(f)[self.n:2*self.n]
        self.errors += int(np.count_nonzero(h != player))
        self.cut_ticks += int(np.count_nonzero(player))
        return np.concatenate([h, player, np.zeros(self.n)])


def run(board, m):
    worlds = list(range(29200, 29208))
    os.environ.pop('LATCH', None)
    brain = ch.Brain(board, 2, m)
    body = ch.WD.Meadow(worlds * 3)
    with patch.object(ch, 'Latch', side_effect=AssertionError):
        brain.reset(body.W)
    assert type(brain.latch) is ch.FeedbackLatch
    test = brain.latch = Lanes(brain.latch, len(worlds))
    for _ in range(round(ch.WD.SECS/ch.WD.DT)):
        body.step(*brain.step(body.obs()))
    return dict(held_mismatches=test.errors, held_active=test.cut_ticks,
                **{k: np.array_split(v, 3) for k,v in body.score().items()})


if __name__ == "__main__":
    board = sys.argv[1]
    result = {}
    for density in [.5,1,2,3]:
        row = result[str(density)] = run(board, density)
        print(board, density, row['held_mismatches'], np.mean(row['points'],1),
              np.mean(row['exhausted_s'],1), flush=True)
        (HERE/f"confirm-{board}.json").write_text(json.dumps(result, default=lambda a:a.tolist(),indent=1)+"\n", encoding="utf8")
