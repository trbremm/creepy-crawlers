"""Export the frozen number-to-angle shelf placements for the BOLT bench.

Run from the root with a new output path:
    python sphero/export_need_reaction.py <models.json>
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'fly' / 'pair_assembly'))
from rejoin import F, export_strip, make_strip

SEEDS = (1, 2, 3)
DENSITIES = (1, 2)
PLACEMENTS = (11, 23, 47)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    F.DN.JIT1 = 1
    F.DN.KEEP_HEAR = False

    models = []
    for seed in SEEDS:
        part = F.lib.load(f'nangle_avg_s{seed}')
        for density in DENSITIES:
            for placement in PLACEMENTS:
                strip = make_strip(part, seed, density, placement)
                models.append(dict(seed=seed, density=density, placement=placement,
                                   model=export_strip(strip)))
    with args.out.open('x', encoding='utf-8') as file:
        json.dump(dict(alpha=float(F.DN.PT.ALPHA), models=models), file,
                  allow_nan=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
