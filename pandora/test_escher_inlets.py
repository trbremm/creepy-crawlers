import json
import unittest

from mendel import escher
from pandora.escher_inlets import HOME, extend, panel, pixels, practice, read, trace


class Inlets(unittest.TestCase):
    def setUp(self):
        self.base = json.loads((HOME/'learning/reader-11.json').read_bytes())
        old,_,self.worlds = panel()
        self.model = extend(self.base,old,[t for t,_ in self.worlds[0][0]])

    def test_address(self):
        q = [t for t,_ in self.worlds[0][1]]
        a,b = q[2],q[4]
        grid = self.base['grid']
        self.assertEqual(pixels(a,grid,2),pixels(b,grid,2))
        grown = self.model['grid']
        self.assertNotEqual(pixels(a,grown,2),pixels(b,grown,2))
        self.assertEqual(grid,grown[:len(grid)])
        marks = list(trace(a,grown,len(grid)))
        self.assertEqual([a[slice(*r['span'])] for r in marks],['circular','sparkling'])
        with self.assertRaises(ValueError):
            extend(self.model,['a'],['b c d e f g h i j k l m'])

    def test_window(self):
        for span in [(0,26),(-1,5),(13,13),(True,2)]:
            with self.assertRaises(ValueError):
                escher.extension(11,*span)
        card = escher.extension(11,13,19)
        with self.assertRaises(ValueError):
            escher.grow(dict(card,labels=[]))
        self.model['gene'] = card
        trained = practice(self.model,self.worlds[0][0],rounds=1)
        changes = {i for a,b in zip(self.model['heads'],trained['heads'])
                   for x,y in zip(a['state']['weights'],b['state']['weights'])
                   for i,(u,v) in enumerate(zip(x,y)) if u!=v}
        self.assertTrue(changes)
        self.assertLessEqual(changes,set(range(13,19)))

    def test_twin_restart(self):
        for i,(_,exam) in enumerate(self.worlds):
            saved = json.loads((HOME/f'inlets/11-{i}.json').read_bytes())
            self.assertEqual(saved['grid'],self.model['grid'])
            prompts, expected = zip(*exam)
            self.assertEqual(read(saved,prompts), list(expected))
            self.assertEqual(read(saved,prompts,{'muteMotor':True}),['']*len(exam))

    def test_six_column_swap(self):
        for seed in (11,29,47):
            for i in range(2):
                recipient, donor = [json.loads((HOME/f'inlets/{seed}-{k}.json').read_bytes())
                                    for k in (i,1-i)]
                for a,b in zip(recipient['heads'],donor['heads']):
                    for x,y in zip(a['state']['weights'],b['state']['weights']):
                        x[13:19] = y[13:19]
                questions,targets = zip(*self.worlds[1-i][1])
                self.assertEqual(read(recipient,questions),list(targets))
