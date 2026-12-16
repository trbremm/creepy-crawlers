"""Can the slow trace identify the source of a remembered pattern?"""
import gzip
import json
from pathlib import Path
import numpy as np
from control import HERE, Present


class Twin(Present):
    # Exchange the two action-attenuated surfaces at the junction only.
    # The entire sensory and actuator history is held fixed.
    def __init__(self, board, arm, tape):
        super().__init__(board)
        self.arm, self.tape, self.index = arm, tape, 0

    def match(self, *args):
        i = self.index
        self.index += 1
        if self.arm == "record":
            pair = super().match(*args)
            self.tape.append(pair)
            return pair
        if self.arm == "exchange":
            return self.tape[i ^ 1]
        field, mismatch = self.tape[i]
        if i % 2 == 0:
            field = np.roll(field, field.size//2)
        return field, mismatch


def experiment(folder):
    board = json.loads((folder/"board.json").read_bytes())
    summary = {}
    for seed in json.loads((folder/"results.json").read_bytes()):
        with gzip.open(folder/f"{seed}.json.gz") as f:
            events = json.load(f)["events"]
        tape = []
        trials = {}
        for arm in ("record","exchange","opposite"):
            ring = Twin(board, arm, tape)
            trace = []
            for event in events:
                out = ring.step(event,[event[k]["signal"] for k in ("past","future")],
                                board["volume"]["body"]["drive"])
                if arm == "record":
                    assert out == event["overlap"]
                trace.append((ring.rest.copy(),ring.bend.copy(),out["pulse"]))
            trials[arm] = trace
        result = dict(distinct_pairs=sum(int(np.max(abs(a[0]-b[0]))>1e-10)
                      for a,b in zip(tape[::2],tape[1::2])), pairs=len(tape)//2)
        for arm in ("exchange","opposite"):
            result[arm] = {key:float(np.max(np.abs(np.array(a)-np.array(b))))
                           for key,a,b in zip(("rest","bend","pulse"),zip(*trials["record"]),
                                             zip(*trials[arm]))}
        assert max(result["exchange"].values()) == 0 < result["opposite"]["rest"]
        summary[seed] = result
    return summary


if __name__ == "__main__":
    print(json.dumps(experiment(HERE/"present"), indent=2))
