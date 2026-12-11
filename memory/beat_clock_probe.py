"""Read the beat of two frozen shelf clocks through an anti-periodic field mode."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np
import torch

from latch import Ring, lib, PT


RELAYS = ("relay_avg_s2", "relay_avg_s3", "relay_dens_norm_s1")
DENSITIES = (0.5, 1, 2, 3)
SEEDS = (31, 47, 59)
TICKS = np.arange(512)
FIT = slice(128, 448)
EVAL = slice(128, None)
NOMINAL = 84


def clock(part, length, density, seed, start=0, include_join=False):
    ring = Ring(part, length, density, seed)
    sites = np.arange(0 if include_join else 1, length + 1)
    basis = np.exp(1j * np.pi * sites / (length + 1)) / len(sites)
    projection = []
    for t in TICKS:
        amplitude = ring.last()
        half = PT.turn(torch.stack((amplitude, torch.zeros_like(amplitude)), dim=-1), "half")
        signal = (torch.zeros_like(amplitude) if t < start
                  else torch.full_like(amplitude, 0.8) if t < start + 16
                  else half[:, 0])
        x = ring.step(signal)[0]
        if include_join:
            x = ring.ar[0, :, 0]
        x = x.numpy()
        projection.append(x @ basis)
    return np.array(projection)


def normalized(z):
    amp = np.abs(z)
    return np.divide(z, amp, out=np.zeros_like(z), where=amp > 1e-12)


def join(a, b):
    return normalized(b) * normalized(a).conj()


def line(z, ticks, window):
    slope, intercept = np.polyfit(ticks[window], np.unwrap(np.angle(z))[window], 1)
    return [float(slope), float(intercept)]


def period(slope):
    return float(2 * np.pi / abs(slope)) if abs(slope) > 1e-6 else None


def calibrate(a, b):
    beat = line(join(a, b), TICKS, FIT)
    return dict(a=line(a, TICKS, FIT), b=line(b, TICKS, FIT), beat=beat)


def aliases(a, b, step):
    t = np.arange(128, min(448, len(a) - step))
    valid = (np.abs(a[t]) >= 0.10) & (np.abs(a[t + step]) >= 0.10)
    single = np.abs(np.angle(a[t + step] * a[t].conj()))
    m = valid & (single <= 0.35)
    result = dict(single_count=int(m.sum()), single_separated=int((single[m] >= 0.25).sum()))
    beat = join(a, b)
    m &= (np.abs(b[t]) >= 0.10) & (np.abs(b[t + step]) >= 0.10)
    separation = np.abs(np.angle(beat[t + step] * beat[t].conj()))
    return dict(**result, paired_count=int(m.sum()), paired_separated=int((separation[m] >= 0.25).sum()))


def evaluate(a, b, equal, calibration):
    phase = join(a, b)
    rate, offset = calibration["beat"]
    reference = np.exp(1j * (rate * TICKS + offset))
    error = np.abs(np.angle(phase * reference.conj()))[EVAL]
    amplitude = [float(np.abs(x[EVAL]).mean()) for x in (a, b)]
    nominal = period(rate)
    measured = period(line(phase, TICKS, EVAL)[0])
    mae = float(error.mean())
    step = round(period(calibration["a"][0]) or len(a))
    return dict(
        amplitudes=amplitude, test_periods=[period(line(x, TICKS, EVAL)[0]) for x in (a, b)],
        calibration_beat_period=nominal, measured_beat_period=measured, circular_mae=mae,
        modulo_time_mae_ticks=mae / abs(rate) if nominal else None,
        passes=bool(min(amplitude) >= 0.10 and nominal is not None
                    and nominal <= len(error) and abs(nominal - NOMINAL) <= 0.2 * NOMINAL
                    and mae <= np.pi / 3),
        aliases=dict(unequal=aliases(a, b, step), equal=aliases(a, equal, step)),
        trace=np.round(np.stack((a.real, a.imag, b.real, b.imag, phase.real, phase.imag), axis=1), 6).tolist(),
    )


@torch.no_grad()
def main():
    a = np.exp(2j * np.pi * TICKS / 12)
    b = np.exp(2j * np.pi * TICKS / 14)
    ideal = evaluate(a, b, a, calibrate(a, b))
    assert ideal["passes"] and np.isclose(ideal["calibration_beat_period"], 84)
    assert ideal["aliases"]["unequal"]["paired_separated"] == ideal["aliases"]["unequal"]["paired_count"]
    assert ideal["aliases"]["equal"]["paired_separated"] == 0
    rows = []
    for name, density in product(RELAYS, DENSITIES):
        part = lib.load(name)
        cal = calibrate(clock(part, 5, density, 701), clock(part, 6, density, 702))
        for seed in SEEDS:
            a = clock(part, 5, density, seed)
            for offset in (0, 2):
                equal = clock(part, 5, density, seed + 100, offset)
                b = clock(part, 6, density, seed + 100, offset)
                rows.append(dict(part=name, density=density, seed=seed, offset=offset,
                                 calibration=cal, **evaluate(a, b, equal, cal)))
        print(name, density, flush=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"beat_clock_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(ideal=ideal, rows=rows), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination, flush=True)


if __name__ == "__main__":
    main()
