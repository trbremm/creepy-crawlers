"""Build the hidden cases from the protocol frozen before the two agent sessions."""
import json
import sys
from pathlib import Path

cases = []
for seed in (1, 2, 3):
    yaw = 0.63 * seed
    for sign in (-1, 1):
        for gap in (0.042, 0.195):
            cases.append(dict(seed=seed, gap=gap, yaw=yaw, angle=yaw + sign * 1.03,
                              skew=sign * 0.21, kick=sign * 0.32))
Path(sys.argv[1]).write_text(json.dumps(cases, indent=2), encoding="utf-8")
