"""Run from the root with python -m pandora.middle_out frankenbolt-opposition."""
import json
import sys
from pathlib import Path
import numpy as np
import torch
from mendel.middle_out import founder, Strand, dna
from .ends import run
from .opponent import Body, anatomy, test, save
from volumes.opponent_bridge import Bridges


@torch.no_grad()
def replay(folder, size):
    path = folder / f"bridge-{size}-1501.json"
    old = json.loads(path.read_bytes())
    board = dna.grow(founder().express())
    K, F, _, signature = anatomy(board)
    assert signature == old["anatomy"]
    device = "cpu" if size == 107 else "cuda"
    sheet = Bridges(board, K, F, tuple(old["shape"]), 1501, device)
    sheet.rest.copy_(torch.as_tensor(np.load(path.with_suffix(".npy")), device=device))
    body = Body(board)
    try:
        actual = test(body, sheet, 1501, device, 6)
        for k, v in old["outcomes"].items():
            np.testing.assert_allclose(actual[k], v, rtol=0, atol=1e-5)
        print("Restart passed", size, flush=True)
    finally:
        body.close()


def experiment(folder):
    base = founder()
    left = base.extend(-1, "cloud", 2)
    right = base.extend(1, "plasticity", .07)
    both = left.extend(1, "plasticity", .07)
    assert both == right.extend(-1, "cloud", 2)
    assert Strand(both.left[:-1], both.right[:-1]) == base
    assert base.express() == dna.write()
    for args in [(1, "cloud", 2), (-1, "cloud", -1), (0, "plasticity", .07)]:
        try:
            base.extend(*args)
        except ValueError:
            continue
        raise AssertionError(args)
    rows = {}
    for key, strand in zip(("base", "left", "right", "both"), (base, left, right, both)):
        assert base.sites().items() <= strand.sites().items()
        card = strand.express()
        row = run(folder, 1501, card["plasticity"], strand)
        if card["cloud"] == 1:
            ref = json.loads((folder / f"ends-{card['plasticity']}.json").read_bytes())[0]
            assert row == ref
        row["source"] = strand.sites()
        rows[key] = row
        print(key, row["report"]["intact"], flush=True)
    save(folder / "middle-out.json", rows)


if __name__ == "__main__":
    torch.set_num_threads(1)
    directory = Path(sys.argv[1])
    experiment(directory)
    for n in (107, 1048600):
        replay(directory, n)

