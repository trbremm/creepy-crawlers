import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from mendel import ink_inward
from . import ink_inward as route


class InwardTest(unittest.TestCase):
    def test_browser_genomes(self):
        card=ink_inward.write()
        self.assertEqual((route.ROOT/'docs/critters/inward_genome.js').read_bytes(),
                         ink_inward.emit(card).encode())
        self.assertEqual(json.loads((route.ROOT/'docs/kraken/inward.json').read_text()),
                         ink_inward.arms())
        with self.assertRaises(ValueError):
            ink_inward.emit(dict(card,answer='seek'))

    def test_restart_return_and_depth(self):
        with TemporaryDirectory() as d:
            folder=Path(d)/'organ'
            data=route.grow('inward',folder)
            self.assertEqual(data,route.verify(folder))
            self.assertEqual(len(data['births']),data['central'])
            self.assertGreater(data['differences'],0)
            self.assertGreater(data['flips'],0)
            (folder/'inward_genome.js').write_text('{}')
            with self.assertRaises(ValueError):
                route.verify(folder)
