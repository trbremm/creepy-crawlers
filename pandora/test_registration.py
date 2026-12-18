import json
from collections import Counter
from unittest import TestCase

from .registration import ROOT, registration, run, TARGET, paired_lessons, exchange

DATA = ROOT/'escher/topology/registration'


class Registration(TestCase):
    def test_growth(self):
        def degree(kind):
            board = registration.grow(registration.write(11,kind))
            return Counter(i for a,b,*_ in board['sensory']['edges'] for i in (a,b))
        for kind in ('turned','rewired'):
            self.assertEqual(degree('grid'),degree(kind))
        with self.assertRaises(ValueError):
            registration.grow(dict(registration.write(11,'grid'),weights=[]))

    def test_identical_exposure_and_selective_reversal(self):
        for seed in (11,29,47):
            hashes = set()
            for kind in registration.KINDS:
                data = json.loads((DATA/f'{seed}-{kind}.json').read_bytes())
                hashes.add(data['lesson_hash'])
                s = data['summary']
                self.assertEqual(s['walks']['mixed'],84)
                self.assertEqual(s['actions'],TARGET)
                self.assertEqual(s['top'],TARGET[:4]+[1,0]+TARGET[6:])
                self.assertEqual(s['low'],TARGET)
                self.assertEqual(data['changes']['original'],TARGET if kind=='turned' else s['top'])
                for mode,traces in data['transplanted'].items():
                    self.assertEqual(traces,data['twin']['results'][mode])
            self.assertEqual(len(hashes),1)

    def test_fresh_restart(self):
        data = json.loads((DATA/'11-turned.json').read_bytes())
        a,b = data['learned']['saved'],data['twin']['saved']
        grown = run(data['gene'],lessons=paired_lessons(11,'paired'))
        self.assertEqual(grown['saved'],a)
        probe = run(data['gene'],saved=a,variants=[exchange(a,b,idx) for idx in ([4,5],[19,20])])
        self.assertEqual(probe['probes'],data['learned']['probes'])
        self.assertEqual(probe['interventions'],[TARGET,TARGET[:4]+[1,0]+TARGET[6:]])
