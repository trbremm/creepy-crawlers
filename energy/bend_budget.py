"""Replay isolated and competing contacts through the frozen skin-to-bend interface."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import torch

import skin_budget as budget
import tentfield as bend


def response_fields(seed):
    skin = budget.drum.load(seed)
    spacing = budget.SPACING
    centers = budget.drum.K.cells(spacing)[0]
    segments = (np.arange(16) + .5) * budget.drum.tt.LENGTH / 16
    cases, fields = [], []
    for old, new in ((24, 48), (48, 24)):
        for side in (0, 1):
            channels = slice(4 * side, 4 * (side + 1))
            pressure = torch.zeros(1, len(centers), 8)
            pressure[0, old, channels] = math.log1p(5)
            conditioning, _ = skin.qs(pressure)
            # Use the same one-sided calibration as the original budget replay.
            calibration = torch.zeros_like(pressure)
            calibration[0, old, :4] = math.log1p(5)
            unit = skin.qs(calibration)[0][0, old]
            use = conditioning / unit
            quiet = torch.zeros_like(use)
            full = torch.full_like(use, budget.CAPACITY)
            state = full
            for tick in range(80):
                state, _ = budget.step(state, use if tick % 2 else quiet, "local")
            for wait in range(max(budget.WAITS)+1):
                if wait in budget.WAITS:
                    for paired in (False, True):
                        probe = pressure.clone()
                        if paired:
                            probe[0, new, channels] = math.log1p(5)
                        q, direction = skin.qs(probe)
                        for arm in ("blank", "fresh", "bypass", "local"):
                            paid = q
                            if arm in ("fresh", "local"):
                                initial = full if arm == "fresh" else state
                                _, amount = budget.step(initial, q/unit, "local")
                                paid = amount * unit
                            elif arm == "blank":
                                paid = quiet
                            field = skin.field(paid, direction, spacing)
                            fields.append(budget.drum.K.to_segments(field.numpy(), spacing, 16)[0])
                            cases.append(dict(skin=seed, old=old, side=side, wait=wait, paired=paired, arm=arm,
                                              sites=[int(np.argmin(abs(segments-centers[p]))) for p in (old,new)]))
                state, _ = budget.step(state, quiet, "local")
    return cases, np.stack(fields)


@torch.no_grad()
def trial():
    rows = []
    for seed in (1, 2, 3):
        cases, fields = response_fields(seed)
        port = torch.from_numpy(bend.ring_of(fields))
        for checkpoint in (1, 2, 3):
            net = bend.Net()
            path = Path(bend.HERE) / "runs" / f"tfield_bend_{checkpoint}_es_2_best.pt"
            net.load_state_dict(torch.load(path, weights_only=True))
            up = down = torch.zeros(len(cases), 16, bend.M)
            own = torch.zeros(len(cases), 16, 6)
            lengths = torch.full_like(own[..., :1], budget.drum.tt.LENGTH/16/.2)
            traces = []
            for tick in range(20):
                signal = torch.zeros_like(port) if tick < 8 else port
                a, up, down = net.step(own, signal, lengths, up, down)
                if tick >= 8:
                    traces.append((a[..., 0]-a[..., 1]).numpy())
            traces = np.stack(traces, axis=-1)
            for i, case in enumerate(cases):
                sites = case["sites"]
                rows.append(dict(**case, bend=checkpoint, field=fields[i, sites, 0].tolist(),
                                 command=traces[i, sites].tolist()))
    return rows


def comparisons(rows):
    for i in range(0,len(rows),4):
        blank, fresh, bypass, local = rows[i:i+4]
        assert [x["arm"] for x in (blank,fresh,bypass,local)] == ["blank","fresh","bypass","local"]
        def magnitude(row):
            return abs(np.array(row["command"])-blank["command"])
        ref, adapted = magnitude(fresh), magnitude(local)
        change = adapted[:,-1]-ref[:,-1]
        yield dict(skin=fresh["skin"], bend=fresh["bend"], old=fresh["old"], side=fresh["side"],
                   paired=fresh["paired"], wait=fresh["wait"], delta=change.tolist(),
                   fresh_latency=[next((t for t,v in enumerate(site,1) if v>=.05),None) for site in ref],
                   local_latency=[next((t for t,v in enumerate(site,1) if v>=.05),None) for site in adapted])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    rows = trial()
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(dict(rows=rows, comparisons=list(comparisons(rows))), file, separators=(",", ":"), allow_nan=False)
