"""Hive 3.0 on memory: the hive hands down a menu, the creature keeps what predicts its own life.

Recall outputs from frankenbolt-horizon/neighbour-responses.npz; targets rebuilt with Mendel
(the stored table replays exactly). Each life is split in time: the creature judges on its first
8 samples (its own recall, full and oldest-missing cues), the exam is its last 7 samples with the
five exam masks. The keep-the-lowest step is a script argmin: a named scaffold for a tissue chooser.

python choosing/hive3.py            -> choosing/hive3.json
python choosing/hive3.py --verify
"""
import gzip
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mendel import horizon_transfer as memory  # noqa: E402
from volumes.oriented import episode  # noqa: E402

HOME = Path(__file__).resolve().parents[1]
HZ = HOME / "frankenbolt-horizon"
OUT = HOME / "choosing/hive3.json"
LIVES = (11, 29, 47)
MS = (1, 2, 3, 5)


def errors():
    """life, recipe(20), mask(7), query(30): mean squared recall error."""
    parent = json.loads((HZ / "fine/genome.json").read_bytes())
    bank = np.load(HZ / "neighbour-responses.npz")
    V = bank["memory_vectors"]
    T = np.zeros((3, 5, 4, 30, 2, 2))
    for n, seed in enumerate(LIVES):
        with gzip.open(HZ / "fine" / f"{seed}.json.gz") as f:
            frames = json.load(f)["events"]
        for i, freq in enumerate((5, 1, 2, 3, 4)):
            for j, span in enumerate((6, 2, 3, 4)):
                board = memory.grow(memory.edit(parent, freq, span))
                S = [episode(board, b, a["roots"][1]) for a, b in zip(frames, frames[1:])]
                T[n, i, j] = np.array([p for _, _, pp in S[:-3] for p in pp])
    E = ((V - T[:, :, :, None]) ** 2).sum(-1).mean(-1)
    stored = np.sqrt(E[..., 0, :].mean(-1)) / .03
    assert np.abs(stored - bank["memory"][..., 0]).max() < 1e-9, "replay"
    return E.reshape(3, 20, 7, 30)


def rms(x, axes):
    return np.sqrt(x.mean(axis=axes)) * 1000  # mm/s^2


def run():
    E = errors()
    hive = (rms(E[:, :, 0, :], -1) + rms(E[:, :, 1, :], -1)) / 2          # whole life, published judge
    own = (rms(E[:, :, 0, :16], -1) + rms(E[:, :, 1, :16], -1)) / 2       # first half, own sensing
    exam = rms(E[:, :, 2:, 16:], (-2, -1))                                # second half, exam masks
    rng = np.random.default_rng(20261216)
    rows = json.loads((HZ / "recursive/memory-traces.json").read_bytes())
    sets = {"whole_menu": [(i, np.arange(20)) for i in range(3)],
            "recursive_sets": [(r["fold"], np.array(r["prefix"] + [e["p"] for e in r["recursive"]])) for r in rows]}
    out = {}
    for name, cases in sets.items():
        acc = {}
        def add(k, v):
            acc.setdefault(k, []).append(v)
        for i, S in cases:
            for k in range(3):
                if k == i:
                    continue
                t = exam[k][S]
                best = t.min()
                order = np.argsort(hive[i][S])
                add("hive_pick", t[order[0]] - best)
                add("own_all", t[np.argmin(own[k][S])] - best)
                for m in MS[1:]:
                    menu = order[:m]
                    add(f"menu{m}_own", t[menu[np.argmin(own[k][S][menu])]] - best)
                    rmenu = rng.choice(len(S), m, replace=False)
                    add(f"random_menu{m}_own", t[rmenu[np.argmin(own[k][S][rmenu])]] - best)
                    add(f"menu{m}_random_pick", t[rng.choice(menu)] - best)
                add("best", best)
        n = len(acc["hive_pick"])
        res = {k: float(np.mean(v)) for k, v in acc.items()}
        h2 = res["hive_pick"]
        res["closed_by"] = {k: float(1 - res[k] / h2) for k in res if k not in ("hive_pick", "best")}
        res["cases"] = n
        out[name] = res
    out["own_vs_exam_corr_top8"] = [float(np.corrcoef(own[k][np.argsort(exam[k])[:8]], np.sort(exam[k])[:8])[0, 1]) for k in range(3)]
    out["own_pick_equals_exam_best"] = [bool(np.argmin(own[k]) == np.argmin(exam[k])) for k in range(3)]
    return out


if __name__ == "__main__":
    res = json.loads(json.dumps(run()))
    if "--verify" in sys.argv:
        if res != json.loads(OUT.read_bytes()):
            raise SystemExit("hive3: results differ")
        print("hive3: replay exact")
    else:
        OUT.write_text(json.dumps(res, indent=1))
        print(json.dumps(res, indent=1))
