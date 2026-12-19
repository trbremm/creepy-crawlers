import json
import unittest
from .k19_onset import ROOT, triplet


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / 'onset0.json').read_bytes())

    def test_equal_storage(self):
        triplet(self.rows,2)
        self.rows[0]['startBytes'] += 1
        with self.assertRaises(AssertionError):
            triplet(self.rows,2)

    def test_wrong_schedule(self):
        staged,immediate,_ = triplet(self.rows,2)
        staged['updates'] = immediate['updates']
        with self.assertRaises(AssertionError):
            triplet(self.rows,2)

    def test_cadence(self):
        _,_,delayed = triplet(self.rows,3)
        delayed['saved']['cells'][0]['births'][0][0] += 1
        with self.assertRaises(AssertionError):
            triplet(self.rows,3)
