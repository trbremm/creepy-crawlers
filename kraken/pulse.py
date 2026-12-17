"""Run from the root with python kraken/pulse.py (Node and NumPy)."""
import json
from pathlib import Path
import subprocess
import numpy as np


def spectrum(x, rate=50):
    # Raw rectangular window. Report both the largest non-DC bin and the
    # amplitude at the original 15 cycles / 8 seconds, even after a shift.
    x = np.asarray(x)
    a = 2 * np.abs(np.fft.rfft(x - x.mean())) / len(x)
    k = a[1:].argmax() + 1
    return dict(sd=round(float(x.std()), 7),
                peak_hz=float(k * rate / len(x)) if x.std() > .000001 else None,
                peak_amplitude=round(float(a[k]), 7),
                at_1_875=round(float(a[15]), 7))


def analyse(data):
    frozen = [spectrum(x) for x in data.pop("freeze")]
    names = "jet effort reach_m speed_m_s torque suction cell25 cell27".split()
    swaps = {k: spectrum(x) for k, x in data.pop("swap").items()}
    turns = data.pop("turnSamples")
    runs = {}
    base = np.array(data["live"])
    for key, rows in data.items():
        x = np.array(rows)
        np.testing.assert_array_equal(x[:200], base[:200])
        runs[key] = dict(zip(names, map(spectrum, x[400:].T)))
    # Row 0 is the first completed tick. Movie frames show even ticks.
    movie = spectrum(base[401::2, 0], 25)
    jet = base[:, 0]
    rises = (np.flatnonzero((jet[1:] > .5) & (jet[:-1] <= .5)) + 2) / 50
    assert movie["peak_hz"] == runs["live"]["jet"]["peak_hz"] == 1.875
    assert sum(x["sd"] > .1 for x in frozen) == 16
    for key in ["cutLink", "cutReverse", "cutReturn"]:
        assert runs[key]["jet"]["at_1_875"] < .1 * runs["live"]["jet"]["at_1_875"]
    assert swaps["16_16_swapTurn"]["sd"] < .001 < swaps["16_16_original"]["sd"]
    return dict(runs=runs, movie=movie, freeze=frozen, swap=swaps,
                turn_rad_s=turns, rises_s=rises.tolist())


if __name__ == "__main__":
    raw = subprocess.check_output(["node", "kraken/pulse.mjs"])
    out = analyse(json.loads(raw))
    Path("kraken/results/pulse.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf8")
