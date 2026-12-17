"""Check the homomorphism, the lost distinction and the downstream question."""
from itertools import product
import math
import unittest

from library.methods import genome, interpreter, trace_flow as flow

A, B = (0, 7), (1, 3)


class Flow(unittest.TestCase):
    def test_composition(self):
        for left, right in product(flow.panel(), repeat=2):
            x, y = flow.summarize(left), flow.summarize(right)
            self.assertEqual(x.then(y), flow.summarize(left+right))
            self.assertEqual(x.then(y).moments(), y.then(x).moments())
            self.assertEqual(x.then(y).then(x), x.then(y.then(x)))
        with self.assertRaises(ValueError):
            flow.summarize([(0., 1.)])

    def test_receiver_classes(self):
        joins = interpreter.load()["joins"]
        for left, right in product(flow.panel(), repeat=2):
            opts = flow.signatures(joins, flow.summarize(left), flow.summarize(right))
            for word, trace in (("replace", right), ("prepend", right+left), ("append", left+right)):
                summary = flow.summarize(trace)
                plain, first = flow.transmit(opts, word, False)
                rich, full = flow.transmit(opts, word, True)
                self.assertEqual(plain, summary.moments())
                self.assertEqual(rich, summary)
                self.assertEqual(first, full[:len(first)])
                split = bool(left and right and word != "replace" and
                             flow.summarize(left).last != flow.summarize(right).last)
                self.assertEqual(len(full)-len(first), int(split))

    def test_address_value_and_continuation(self):
        run = interpreter.runner()
        last = interpreter.probe(["keep","last"], ["replace","once","copy"])
        x, y = [A,A,B], [A,B,A]
        self.assertEqual(flow.summarize(x).moments(), flow.summarize(y).moments())
        self.assertEqual(run(last, x, 1), [B])
        self.assertEqual(run(last, y, 1), [A])
        joins = interpreter.load()["joins"]
        for b in (B, (1, 8)):
            opts = flow.signatures(joins, flow.summarize([A,b]), flow.summarize([A]))
            result, bits = flow.transmit(opts, "prepend", True)
            self.assertEqual(result.last, b[1]-b[0])
            self.assertEqual(len(bits), 2 if b == B else 1)

    def test_numerical_shelf(self):
        recipes = genome.replay()
        for rows in flow.panel():
            observed = flow.metrics(flow.summarize(rows).moments())
            if not rows:
                self.assertIsNone(observed)
                continue
            for name, recipe in recipes.items():
                self.assertTrue(math.isclose(observed[name], genome.run(recipe, rows), abs_tol=1e-12))

    def test_unavailable_bit(self):
        opts = flow.signatures(interpreter.load()["joins"], flow.summarize([A,B]), flow.summarize([A]))
        with self.assertRaises(ValueError):
            flow.receive(opts, lambda group: None)
