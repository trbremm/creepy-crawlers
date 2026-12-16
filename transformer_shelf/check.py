"""Replay with python -m transformer_shelf.check from the project root."""
from itertools import product
import sys
import time
import unittest

import numpy as np
import torch

from volumes import artifacts as ar, engine
from volumes.field_board import compile_board
from volumes.tensor_ir import BOARDS, original
from .attention import SignedAttention
from .fields import runner
from .radial import radial
from .scalar import ScalarBlock


def error(a, b):
    a, b = [torch.as_tensor(x, dtype=torch.float64) for x in (a, b)]
    torch.testing.assert_close(a, b, atol=ar.TOLERANCE, rtol=0)
    return (a-b).abs().max().item()


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.threads = torch.get_num_threads()
        torch.set_num_threads(1)

    @classmethod
    def tearDownClass(cls):
        torch.set_num_threads(cls.threads)

    def test_scalars(self):
        for op, (types, _, fn) in engine.OPS.items():
            lanes = [[False, True] if t == engine.FLAG else [-1., -.5, 0., .5, 1.]
                     for t in types]
            if op in ("threshold", "clip"):
                lanes[1] = [0., .5, 1.]
            cases = list(product(*lanes))
            y = ScalarBlock(op)(torch.tensor(cases, dtype=torch.float64))
            self.assertEqual(y.tolist(), [fn(*row) for row in cases])
            print(op, len(cases))

    def test_boards(self):
        for name in ("relay", "fly", "mixed"):
            payload = ar.build(ar.read(BOARDS / (name + ".json")))["payload"]
            print(name, ar.field_replay(payload, runner(payload["board"])))

    def test_memory(self):
        for task, seed, density in [("relay", 3, 1)] + [
                ("fly", s, d) for s in (1, 2, 3) for d in (1, 2)]:
            spec = original(task)
            if task == "fly":
                spec["part"].update(seed=seed, density=density)
            board = compile_board(spec)
            ref, net = ar.field_runner(board), runner(board)
            n = net.block.size
            basis = torch.eye(n, dtype=torch.float64)
            expected = torch.zeros_like(basis)
            for i, links in enumerate(ref.links):
                for j, weight in links:
                    expected[j, i] += weight
            active = ref.cells
            impulse = error(net.block.mix(basis)[:, active], expected[:, active])
            control = SignedAttention(expected.T)
            control.gain.sign_()
            gap = (control(basis) - expected).abs().max().item()
            self.assertGreater(gap, ar.TOLERANCE)
            worst = 0.
            traces = []
            for sign in (-1, 1):
                ref.reset()
                net.reset()
                trace = []
                for x in [sign * .5] + [0.] * 64 + [.03125, 0.]:
                    row = ({"signal": x} if task == "relay" else
                           {k: [x, -x/2] if k == "eye" else [0., 0.]
                            for k in ref.program["inputs"]})
                    a, b = ref.step(row), net.step(row)
                    worst = max(worst, error(list(a.values()), list(b.values())),
                                error(list(ref.states.values()), torch.stack(list(net.states.values()))))
                    trace.append(next(iter(b.values())))
                traces.append(torch.tensor(trace, dtype=torch.float64))
            delta = (traces[1] - traces[0]).abs()
            self.assertEqual(delta[0].max().item(), 0.)
            self.assertGreater(delta[1].max().item(), .001)
            self.assertGreater(delta[-1].max().item(), ar.TOLERANCE)
            print(task, seed, density, "basis/unit gain control/state+port/delta1/delta66",
                  impulse, gap, worst, delta[1].max().item(), delta[-1].max().item())

    def test_radial(self):
        sys.path.insert(0, str(BOARDS.parents[1] / "agent_shelf/information"))
        try:
            import raw_volume as raw
        finally:
            sys.path.remove(str(BOARDS.parents[1] / "agent_shelf/information"))
        v = raw.v
        cube = torch.tensor(v.b.CUBE)
        s, c = np.indices((8, 128)).reshape(2, -1)
        for seed in (11, 29, 47):
            for job in ("reader", "branch", "raw"):
                block = radial(job, seed)
                p = v.load(f"hive_{job}_s{seed}")
                if job == "raw":
                    basis = raw.links(np.random.default_rng(111), 1)
                    x = raw.inputs(s, c)
                    actual = torch.stack(block.scan(torch.tensor(s), torch.tensor(c)), -1)
                    expected = raw.compile_cell(p).reshape(-1, 2)
                else:
                    basis = v.basis() if job == "reader" else v.b.deployment()
                    x = 2 * v.b.CUBE - 1
                    actual = block.bits(cube)
                    expected = v.cell(p, basis)(*v.b.CUBE.T)
                    r, a, b = cube.T
                    target = r * (a == b) if job == "reader" else torch.where(r.bool(), b, a)
                    self.assertTrue(torch.equal(actual, target))
                np.testing.assert_array_equal(actual.numpy(), expected)
                z = np.tanh(x @ (basis @ p["curves"]) + p["bias"]).mean(0) @ p["read"]
                print(job, seed, len(x), error(block(torch.tensor(x).double()), z))


if __name__ == "__main__":
    start = time.perf_counter()
    result = unittest.main(exit=False)
    print("seconds", time.perf_counter()-start)
    sys.exit(not result.result.wasSuccessful())
