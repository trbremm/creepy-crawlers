import json
import unittest
from .escher_track import FIELD, observe, read_png, escher_track
from .escher_track_pairs import exposures


class Tracking(unittest.TestCase):
    def setUp(self):
        folder = FIELD.parent/'motion'
        state = json.loads((folder/'11.json').read_bytes())
        self.gene,self.saved = state['gene'],state['saved']
        self.frames = [read_png(folder/f'frame-{i}.png') for i in range(2,6)]

    def test_validation(self):
        with self.assertRaises(ValueError):
            escher_track.grow(dict(self.gene,radius=7))
        with self.assertRaises(ValueError):
            observe(self.gene,self.frames[:1],paired=True)

    def test_restart(self):
        whole = observe(self.gene,self.frames,self.saved)
        mid = observe(self.gene,self.frames[:2],self.saved)
        tail = observe(self.gene,self.frames[2:],mid['state'])
        self.assertEqual(tail['result'],whole['result'][2:])
        self.assertEqual(tail['state'],whole['state'])
        blank,back = tail['result']
        self.assertEqual(blank['forecast'],[-2,-2])
        self.assertIsNone(blank['ports'])
        self.assertIsNone(blank['seen'])
        self.assertEqual(back['seen'],[-3,-3])
        cut = observe(self.gene,self.frames,self.saved,position=True)
        self.assertTrue(all(r['seen'] is None for r in cut['result']))

    def test_registered_changes(self):
        _,_,frames,expected = exposures()
        self.assertEqual(expected[0],[[-4,2],[6,-2]])
        result = observe(self.gene,frames[:8],paired=True,register=True)
        self.assertEqual([[p['seen'] for p in pair] for pair in result['result'][1::2]],
                         expected[:4])
