"""Matched regrasp comparison using the existing wrap fixture."""
import json
from itertools import product
from pathlib import Path
import sys

import tentacle_wrap_buffer_probe as bench


class Regrasp(bench.BufferedWrap):
    def __init__(self, world, touch, arm, program):
        super().__init__(world, touch, "held" if arm == "regrasp" else arm, program)
        self.allow_regrasp = arm == "regrasp"
        self.program = program
        self.missing = 0
        self.requests = 0

    def __call__(self, world, own, points, tick):
        if self.allow_regrasp:
            contact = any(k >= self.first for k in world.contacts())
            self.missing = 0 if contact else self.missing + 1
            if self.missing == 3 and self.done.any():
                self.requests += 1
                self.reference[:] = world.T.d.qpos[:world.n]
                self.buffers = [bench.Runner.from_program(self.program) for _ in self.buffers]
                self.done[:] = False
                self.paused.clear()
        return super().__call__(world, own, points, tick)


def main(output):
    bench.BufferedWrap = Regrasp
    descriptor = json.loads((bench.VOLUMES / "examples/reflex_history_buffer.json").read_text())
    program = bench.Compiler(descriptor).build()
    rows = []
    for n, seed in product(bench.SIZES, bench.SEEDS):
        for i, obj in enumerate(bench.stock.sample_objects(bench.COUNT, seed)):
            for arm in (*bench.ARMS, "regrasp"):
                requests = []

                class Instrumented(Regrasp):
                    def __init__(self, *args):
                        super().__init__(*args)
                        requests.append(self)

                bench.BufferedWrap = Instrumented
                result = bench.episode(obj, n, arm, program)
                rows.append(dict(n=n, seed=seed, index=i, arm=arm,
                                 regrasp_requests=sum(r.requests for r in requests), **result))
        print(f"{n} segments, seed {seed}: {len(rows)} arm-worlds", flush=True)
    with Path(output).open("x", encoding="utf-8") as file:
        json.dump({"mujoco": bench.stock.mujoco.__version__, "rows": rows}, file, allow_nan=False)


if __name__ == "__main__":
    main(sys.argv[1])
