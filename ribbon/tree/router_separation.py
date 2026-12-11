"""Measure separation between intended and competing tree-router sockets."""

import argparse
import json
from pathlib import Path

import torch

from router_school import layout


def measure(reach, use_phase, copies, placement):
    _, distances = layout(7, "hyp", copies, placement, reach, use_phase)
    by_socket = distances.reshape(len(distances), -1, copies).mean(dim=-1)
    # Layout stores the intended socket for receiver i at column i.
    intended = by_socket.diagonal().clone()
    by_socket.fill_diagonal_(torch.inf)
    competitor = by_socket.min(dim=1).values
    gap = competitor - intended
    return {
        "reach": reach,
        "phase": use_phase,
        "density": copies / 2,
        "placement": placement,
        "receivers": len(intended),
        "competitor_closer_or_tied": int((gap <= 0).sum()),
        "furthest_intended": float(intended.max()),
        "nearest_competitor": float(competitor.min()),
        "smallest_local_gap": float(gap.min()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    rows = [
        measure(reach, use_phase, copies, placement)
        for reach in (1.0, 0.75, 0.625, 0.5)
        for use_phase in (True, False)
        for copies in (2, 6)
        for placement in (3411, 3412, 3413)
    ]
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(rows, output, indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()
