import json
import subprocess
import unittest
from .cord import study,ROOT
from .hemispheres import worker
from .compass import Arena


class Cord(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config=study()

    def test_symmetry(self):
        rows=json.loads(subprocess.check_output(['node','pandora/cord.mjs'],cwd=ROOT,
                       input=json.dumps(self.config['board']).encode()))['sweep']
        for r in rows:
            self.assertEqual(r['quiet']['opposed'],0)
            self.assertLess(r['against']['center'],1e-10)
            self.assertGreater(r['against']['opposed'],1e-4)
            self.assertLess(r['aligned']['opposed'],1e-10)
            self.assertAlmostEqual(r['unequal']['a'],r['mirror']['b'])
            self.assertAlmostEqual(r['unequal']['b'],r['mirror']['a'])

    def test_restart(self):
        a=Arena('yang',391)
        cmd=dict(speed=0.,heading=0.)
        samples=[]
        expected=[]
        with worker() as w:
            w(**self.config,cut={'rebid':True})
            for i in range(70):
                sample=a.advance(cmd,.1)
                cmd=w(sample=sample)
                if i==31:
                    mid=w(save=True)
                if i>31:
                    samples.append(sample)
                    expected.append(cmd)
            final=w(save=True)
            self.assertTrue(any(x for row in final['cord']['local']['predict'][0] for x in row))
        with worker() as again:
            again(**self.config,cut={'rebid':True},saved=mid)
            self.assertEqual(expected,[again(sample=x) for x in samples])
            self.assertEqual(final,again(save=True))
