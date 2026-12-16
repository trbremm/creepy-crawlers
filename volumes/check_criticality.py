"""Independent checks of the static feedback analysis."""
import unittest
import numpy as np
from .criticality_report import components, summarize, jacobian, cell_update, analyze


class CriticalityChecks(unittest.TestCase):
    def test_fly_port_in_portable_runner(self):
        import json
        from pathlib import Path
        from .field_board import compile_board
        from .portable import FieldRunner

        here = Path(__file__).parent
        for seed, period in ((1, 2), (2, 1), (3, 2)):
            with self.subTest(seed=seed):
                spec = json.loads((here / "boards/fly.json").read_text())
                spec["part"]["seed"] = seed
                board = compile_board(spec)
                report = analyze(board, np.zeros((2, 2)))["cell"]
                record = here / "results" / f"fly_static_port_s{seed}_20261211.json"
                saved = json.loads(record.read_text())["cell"]
                self.assertEqual(report["period"], period)
                np.testing.assert_allclose(report["output_arrows"], saved["output_arrows"], atol=1e-8)
                runner = FieldRunner(board)
                # Only lean has the two inputs being probed (eye, flow).
                zero = {name: [0., 0.] for name in board["program"]["inputs"]}
                for _ in range(report["iterations"] - 1):
                    runner.step(zero)
                for tick in range(3):
                    np.testing.assert_allclose(runner.step(zero)["lean"],
                                               report["output_arrows"][tick % period], atol=1e-8)

    def test_known_modes(self):
        for value in (.8, 1., 1.2):
            self.assertAlmostEqual(summarize(np.diag([value, .5]))['spectral_radius'], value)
        nonnormal = summarize(np.array([[.5, 3.], [0., .5]]))
        self.assertAlmostEqual(nonnormal['spectral_radius'], .5)
        self.assertGreater(nonnormal['singular_gain'], 1.)

    def test_delayed_cycle(self):
        program = {'steps': [[0, 'copy', [[1, 1, '0']]], [1, 'copy', [[0, 0, '0']]]]}
        self.assertEqual(components(program)['cycles'], [[0, 1]])
        program['steps'][0][2][0][0] = -1
        self.assertEqual(components(program)['cycles'], [])

    def test_fixed_input_jacobian(self):
        part = dict(alpha=.4, weights=dict(n=3, A=[0., .2, -.1], base=[0., .3, -.2],
            isf=[True, False, False], fa=[[1., 0.], [0., 0.], [0., 0.]],
            fb=[[0., 0.], [0., 0.], [0., 0.]],
            W={'i':[1,1,2], 'j':[0,2,1], 'w':[.6,-.4,.7]}))
        x = np.array([.3, -.4, .2]); inputs = np.array([[.3, 0.], [0., 0.]])
        J = jacobian(part, x); eps = 1e-6
        for k in range(2):
            delta = np.zeros(3); delta[k+1] = eps
            measured = (cell_update(part, x+delta, inputs)[1:] - cell_update(part, x-delta, inputs)[1:]) / (2*eps)
            np.testing.assert_allclose(measured, J[:, k], rtol=1e-8, atol=1e-8)

    def test_period_two(self):
        part = dict(kernel='fly_field_adder', seed=1, density=1, alpha=1.,
            weights=dict(n=2, A=[0., 0.], base=[0., .01], isf=[True, False],
                         fa=[[1., 0.], [0., 0.]], fb=[[0., 0.], [0., 0.]],
                         W={'i':[1], 'j':[1], 'w':[-2.5]}))
        board = dict(format='field-board-v1', part=part, program={'steps':[]})
        result = analyze(board, np.zeros((2, 2)))['cell']
        self.assertEqual(result['period'], 2)
        self.assertLess(result['spectral_radius'], 1.)
        self.assertLess(result['finite_difference_max_error'], 1e-8)


if __name__ == '__main__': unittest.main()
