import json
from pathlib import Path
from unittest import TestCase

from .topology import escher, paired_lessons, worker
from .topology_transfer import panel, measure


class Topology(TestCase):
    def test_strip_direction(self):
        worlds,expected,_ = panel(6103,1)
        self.assertNotEqual(expected[8],expected[9])
        for medium in ['graph','cloud','text']:
            self.assertNotEqual(worlds[8]['views'][medium],worlds[9]['views'][medium])
        self.assertEqual(worlds[8]['views']['bare'],worlds[9]['views']['bare'])

    def test_practice_boundary(self):
        data = paired_lessons(11,'paired')
        opposite = paired_lessons(11,'crossed')
        self.assertEqual(data['pairs'],opposite['pairs'])
        self.assertTrue(all(any(x[:2]) for x,_ in data['pairs']))
        self.assertTrue(all(a==b and x!=y and not any(x[:2])
                            for (a,x),(b,y) in zip(data['matches'],opposite['matches'],strict=True)))
        self.assertTrue(all(sum(x)<=2 for x,_ in data['stars']))

    def test_new_world_and_cut(self):
        worlds,expected,maps = panel(6103,2)
        board = escher.grow(escher.retina(11))
        saved = worker(board,[],[],training=paired_lessons(11,'paired'))['saved']
        root = Path(__file__).resolve().parents[1]
        stored = json.loads((root/'escher/topology/paired/11.json').read_bytes())
        self.assertEqual(stored['saved'],saved)
        run = worker(board,worlds,['mixed','bridge','bare'],saved)
        self.assertEqual(run['saved'],saved)
        scores = {a:measure(t,expected,maps) for a,t in run['results'].items()}
        self.assertEqual(scores['mixed'],dict(stars=16,both_paths=2,cycle_maps=2))
        for arm in ['bridge','bare']:
            self.assertEqual(scores[arm]['both_paths'],0)
            self.assertEqual(scores[arm]['cycle_maps'],0)
