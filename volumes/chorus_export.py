"""Export a chorus board for the toy and a noise-free reference run for the JS replay check.

python -m volumes.chorus_export   ->  docs/volume/chorus-board.json, volumes/chorus_reference.json
"""
import json
import numpy as np
from mendel import chorus as dna
from volumes import chorus as vol

ARMS = ["fixed", "homeo_slow", "time", "space", "moving", "moving_comm", "shuffled", "incoherent", "walsh"]


def board_json(board):
    c = board["card"]
    return dict(n=len(board["idx"]), k=board["idx"].shape[1], xyz=board["xyz"].ravel().tolist(),
                idx=board["idx"].ravel().tolist(), w=board["w"].ravel().tolist(), inp=board["inp"].tolist(),
                bias=board["bias"].tolist(), waves=board["waves"].ravel().tolist(), phases=board["phases"].tolist(),
                unit_phases=board["unit_phases"].ravel().tolist(), shuffle=board["shuffle"].tolist(),
                walsh_space=board["walsh_space"].tolist(), periods=c["periods"], comm_periods=c["comm_periods"],
                parities=c["parities"], homeo_rates=c["homeo_rates"], card=c)


def reference(board, ticks=300):
    c = dict(board["card"], noise=0.0)
    b = dict(board, card=c)
    rng = np.random.default_rng([c["seed"], 2, 11])
    n = len(board["idx"])
    y0 = (1e-7 * rng.choice([-1.0, 1.0], n)).tolist()
    out = {}
    for arm in ARMS:
        r = vol.run(b, arm, 2, ticks, gain=1.5, snapshots=(ticks - 1,))
        x = r["shots"][ticks - 1]["x"]
        out[arm] = dict(lyap=r["lyap"].tolist(), x=x[:50].tolist(), absmean=float(np.abs(x).mean()))
    rng = np.random.default_rng([c["seed"], 2])
    bits = rng.choice(np.array([-1.0, 1.0]), ticks + 8)
    return dict(ticks=ticks, gain=1.5, spread=c["spread"], bits=bits.tolist(), y0=y0, arms=out)


ARROW = [("arrow", 1), ("arrow", 4), ("arrow", 8), ("loop", 4), ("wide", 4)]


def arrow_reference(board, ticks=200):
    """A noise-free reference for the time-axis page (volumes/chorus_arrow.py)."""
    from volumes import chorus_arrow as arrow
    c = dict(board["card"], noise=0.0)
    b = dict(board, card=c)
    rng = np.random.default_rng([c["seed"], 3])
    bits = rng.choice(np.array([-1.0, 1.0]), ticks)
    out = {}
    for arm, slices in ARROW:
        idx, w, s_of, mask = arrow.layered(b, slices, "arrow_wide" if arm == "wide" else arm)
        inp = b["inp"] * mask
        inp = inp / (np.std(inp[mask > 0]) + 1e-12)
        x = np.zeros(len(idx))
        for t in range(ticks):
            x = np.tanh(1.5 * (w * x[idx]).sum(1) + b["bias"] + .6 * bits[t] * inp)
        out[f"{arm}-{slices}"] = dict(x=x[:50].tolist(), absmean=float(np.abs(x).mean()))
    return dict(ticks=ticks, gain=1.5, loudness=.6, bits=bits.tolist(), arms=out)


if __name__ == "__main__":
    board = dna.grow(dna.write(points=1000, seed=1, spread=.3, arms=["moving"]))
    json.dump(board_json(board), open("docs/volume/chorus-board.json", "w"), separators=(",", ":"))
    json.dump(reference(board), open("volumes/chorus_reference.json", "w"), separators=(",", ":"))
    json.dump(arrow_reference(board), open("volumes/arrow_reference.json", "w"), separators=(",", ":"))
