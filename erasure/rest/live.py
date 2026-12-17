"""Run python -m erasure.rest.live hand and repeat with dial."""
import json
import os
import sys
from unittest.mock import patch
import numpy as np
from erasure.fatigue.confirm import Lanes
from .school import ch, DENSITIES, HERE


def run(board, density, worlds):
    brain = ch.Brain(board, 2, density)
    body = ch.WD.Meadow(worlds * 3)
    with patch.object(ch, 'Latch', side_effect=AssertionError), \
            patch.object(ch, 'LATCH_ON', None), patch.object(ch, 'LATCH_OFF', None):
        brain.reset(body.W)
    test = brain.latch = Lanes(brain.latch, len(worlds))
    for _ in range(round(ch.WD.SECS/ch.WD.DT)):
        body.step(*brain.step(body.obs()))
    return dict(held_mismatches=test.errors, held_active=test.cut_ticks,
                **{k: np.array_split(v, 3) for k,v in body.score().items()})


if __name__ == "__main__":
    ch.torch.set_num_threads(1)
    os.environ.pop("LATCH", None)
    board = sys.argv[1]
    result = dict(worlds=list(range(31400, 31408)), lanes=["teacher", "fit", "cut"])
    for density in DENSITIES:
        row = result[str(density)] = run(board, density, result["worlds"])
        print(board, density, row["held_mismatches"], np.mean(row["points"], 1),
              np.mean(row["exhausted_s"], 1), flush=True)
        (HERE/f"{board}.json").write_text(json.dumps(result, default=lambda a:a.tolist(), indent=1)+"\n", encoding="utf8")
