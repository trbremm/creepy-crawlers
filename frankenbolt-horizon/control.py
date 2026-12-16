"""Replay the ring on fixed histories with and without the two imagined inputs."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from volumes.horizon import Present


class Control(Present):
    def __init__(self, board, arm):
        super().__init__(board)
        self.arm = arm
        self.calls = 0

    def match(self, *args):
        field, mismatch = super().match(*args)
        self.calls += 1
        if self.arm == "observation":
            field = np.zeros_like(field)
        if self.arm == "rotate_reverse" and self.calls % 2 == 0:
            field = np.roll(field, field.size//4)
        return field, mismatch


def rms(x):
    return float(np.mean(np.square(x))**.5)


def audit(folder):
    board = json.loads((folder/"board.json").read_bytes())
    summary = json.loads((folder/"results.json").read_bytes())
    pooled = {lag:{k:rms([r["blind"][lag][k] for r in summary.values()])
                   for k in scores} for lag,scores in next(iter(summary.values()))["blind"].items()}
    output = {}
    for seed in summary:
        with gzip.open(folder/f"{seed}.json.gz") as f:
            record = json.load(f)
        rings = {a:Control(board,a) for a in ("full","observation","rotate_reverse")}
        traces = {a:[] for a in rings}
        for event in record["events"]:
            signals = [event[k]["signal"] for k in ("past","future")]
            for arm, ring in rings.items():
                res = ring.step(event, signals, board["volume"]["body"]["drive"])
                if arm == "full":
                    assert res == event["overlap"]
                traces[arm].append(ring.rest.copy())
        full = np.array(traces["full"])
        assert np.isfinite(full).all() and np.max(abs(full)) <= 1
        output[seed] = {arm:dict(relative_difference=rms(full-v)/rms(full),
                                cosine=float(np.vdot(full,v)/np.linalg.norm(full)/np.linalg.norm(v)))
                        for arm,v in traces.items() if arm != "full"}
    return dict(pooled_rmse=pooled,rest_trace=output)


if __name__ == "__main__":
    print(json.dumps(audit(HERE/"present"), indent=2, allow_nan=False))
