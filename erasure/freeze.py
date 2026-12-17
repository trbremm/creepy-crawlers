"""Build the playing colony from the observed examples only. No swap-school import."""
import json
from pathlib import Path
import subprocess
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from playground.highlife.readout import fit
from .projection import learn, predict


def freeze(patches, seen, labels, colony):
    guesses = predict(learn(patches[seen], labels), patches)
    guesses[seen] = labels
    ids = np.flatnonzero(guesses)
    features = np.c_[colony["x"], np.ones(len(patches))]
    weights, *_ = fit(features[ids], guesses[ids])
    return dict(colony["model"], weights=weights.tolist())


if __name__ == "__main__":
    home = Path(__file__).resolve().parent
    HERE = home.parent/"playground/highlife"
    examples = json.loads((home/"examples.json").read_text())
    seen = np.array(list(map(int, examples)))
    patches = (np.arange(512)[:, None] >> np.arange(9)) & 1
    data = json.loads(subprocess.check_output(["node", HERE/"bench.cjs", "grow", "11"]))
    player = freeze(patches, seen, np.array(list(examples.values())), data)
    Path(__file__).with_name("player.js").write_text(
        "globalThis.ErasurePlayer="+json.dumps(player)+";\n", encoding="utf8", newline="\n")
