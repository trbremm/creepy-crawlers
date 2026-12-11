"""Stack exact clock, relative phase, and reference-write sockets."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np
import torch

from beat_clock_probe import DENSITIES, RELAYS, SEEDS, TICKS, clock, join, lib, line, period


MODES = (("exact", "exact"), ("shelf", "exact"), ("exact", "shelf"), ("shelf", "shelf"))
START = 128
WRITE = 129
NOMINAL_RATE = -2 * np.pi / 84


def exact_clock(length, offset):
    """Shift one real sample per tick, with a sign flip at the ring seam."""
    sites = np.arange(length + 1)
    basis = np.exp(1j * np.pi * sites / len(sites))
    state = basis.real.copy()
    samples = np.zeros(len(TICKS), dtype=complex)
    for t in range(offset, len(samples)):
        samples[t] = state @ basis / len(sites)
        state = np.roll(state, 1)
        state[0] = -state[0]
    return samples


def write_phase(relative, amplitude_ok, gate_kind):
    memory = None
    outputs = np.full(len(TICKS), np.nan + 1j * np.nan)
    c = 0.0
    gate_was_open = False
    writes = []
    for t in TICKS:
        drive = float(START <= t < START + 6)
        c += 0.25 * (drive - c)
        gate = c**2 / (c**2 + 0.35**2) >= 0.5
        event = gate and not gate_was_open if gate_kind == "hill" else t == WRITE
        if event and amplitude_ok[t]:
            memory = relative[t]
            writes.append(int(t))
        if memory is not None:
            outputs[t] = relative[t] * memory.conjugate()
        gate_was_open = gate
    return writes, outputs


def evaluate(a, b, cal):
    relative = join(a, b)
    enough = (np.abs(a) >= 0.10) & (np.abs(b) >= 0.10)
    writes, referenced = write_phase(relative, enough, "hill")
    hard_writes, hard = write_phase(relative, enough, "hard")
    assert writes == hard_writes and np.array_equal(referenced, hard, equal_nan=True)
    ref = referenced[WRITE:]
    relative_cal, rate = cal
    calibrated = relative[WRITE:] * relative_cal.conjugate()
    nominal = np.exp(1j * NOMINAL_RATE * (TICKS[WRITE:] - WRITE))
    device_rate = np.exp(1j * rate * (TICKS[WRITE:] - WRITE))
    error = np.abs(np.angle(ref * nominal.conjugate()))
    full_amp = [float(np.abs(x[WRITE:]).mean()) for x in (a, b)]
    measured = period(line(relative, TICKS, slice(WRITE, None))[0])
    mae = float(error.mean()) if writes else None
    return dict(
        writes=writes, hard_write_matches=True, amplitude=full_amp,
        measured_beat=measured, nominal_mae=mae,
        max_nominal_error=float(error.max()) if writes else None,
        calibrated_relative_mae=float(np.abs(np.angle(ref * device_rate.conjugate())).mean()) if writes else None,
        no_write_nominal_mae=float(np.abs(np.angle(calibrated * nominal.conjugate())).mean()),
        initial_no_write_error=float(abs(np.angle(calibrated[0]))),
        passes=bool(writes and min(full_amp) >= 0.10 and measured is not None
                    and abs(measured - 84) <= 16.8 and mae <= np.pi / 3),
        trace=[[round(z.real, 6), round(z.imag, 6)] for z in ref] if writes else None,
    )


def phase_calibration(a, b):
    relative = join(a, b)
    rate, _ = line(relative, TICKS, slice(128, 448))
    return relative[WRITE], rate


@torch.no_grad()
def main():
    exact_a = exact_clock(5, 0)
    exact_b = {off: exact_clock(6, off) for off in (0, 2)}
    exact_cal = phase_calibration(exact_a, exact_b[0])
    exact = [dict(offset=off, **evaluate(exact_a, b, exact_cal)) for off, b in exact_b.items()]
    for row in exact:
        assert row["passes"] and row["max_nominal_error"] < 1e-8
        assert np.isclose(row["measured_beat"], 84) and row["writes"] == [WRITE]
    assert exact[0]["trace"] == exact[1]["trace"]

    rows = []
    for name, density in product(RELAYS, DENSITIES):
        part = lib.load(name)
        cal_a = clock(part, 5, density, 701, include_join=True)
        cal_b = clock(part, 6, density, 801, include_join=True)
        for seed in SEEDS:
            shelf_a = clock(part, 5, density, seed, include_join=True)
            for off in (0, 2):
                shelf_b = clock(part, 6, density, seed + 100, off, include_join=True)
                for kind_a, kind_b in MODES[1:]:
                    a = exact_a if kind_a == "exact" else shelf_a
                    b = exact_b[off] if kind_b == "exact" else shelf_b
                    cal = phase_calibration(exact_a if kind_a == "exact" else cal_a,
                                            exact_b[0] if kind_b == "exact" else cal_b)
                    rows.append(dict(part=name, density=density, seed=seed, offset=off,
                                     sockets=[kind_a, kind_b], calibration_rate=cal[1],
                                     **evaluate(a, b, cal)))
        print(name, density, flush=True)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"beat_socket_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(exact=exact, rows=rows), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination, flush=True)


if __name__ == "__main__":
    main()
