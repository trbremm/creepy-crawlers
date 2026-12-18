import json
from itertools import product
from pathlib import Path
import unittest
import numpy as np
from .ink_modes import pair, targets, transform, encode, decode, study, example
from pandora.escher_time import trace

HOME=Path(__file__).parent/"modes"


class Modes(unittest.TestCase):
    def test_roundtrip(self):
        for seed in (11,29,47):
            rng=np.random.default_rng(seed)
            for shape in ((1,1),(3,4),(12,17),(5,9,16),(32,5,3)):
                x=rng.normal(size=shape)
                np.testing.assert_allclose(decode(encode(x)),x,atol=1e-12)
                self.assertAlmostEqual(np.sum(x*x),np.sum(transform(x)**2))
        with self.assertRaises(ValueError):
            transform([[np.nan]])

    def test_signed_contact(self):
        self.assertEqual(targets(),json.loads((HOME/"contacts.json").read_bytes()))
        for lesson in targets():
            u,v=lesson["input"]
            m,n=lesson["widths"]
            s,d=lesson["output"]
            np.testing.assert_allclose(pair(s,d,m,n),(u,v),atol=1e-12)
            np.testing.assert_allclose(pair(v,u,n,m),(s,-d),atol=1e-12)
        # With one channel cut, reversal cannot be recovered.
        self.assertEqual(pair(1,0,1,1)[0],pair(0,1,1,1)[0])
        self.assertLess(pair(0,1,1,1)[1],0)

    def test_archive(self):
        p=trace((5,3,2),(0,1,0))
        movie=decode(json.loads((HOME/"sample.json").read_bytes()))
        xy=[list(reversed(np.unravel_index(frame.argmax(),frame.shape))) for frame in movie]
        np.testing.assert_array_equal(np.array(xy)-[0,1],p)
        self.assertEqual(example(p)["changed"],12)

    def test_new_lengths(self):
        for shape in product((4,6,7),repeat=3):
            base=study(shape)
            self.assertEqual(base["jointClock"]["exact"],4)
            self.assertEqual(base["jointClock"]["interaction"],0)
            self.assertLess(base["globalClock"]["exact"],4)
            counter=study(shape,True)["jointClock"]
            self.assertEqual(counter["exact"],2)
            before=base["jointClock"]["power"]
            expected=before.copy()
            expected[6],expected[2]=before[2],0
            self.assertEqual(counter["power"],expected)
            self.assertAlmostEqual(counter["interaction"],before[2]/sum(before[1:]))
