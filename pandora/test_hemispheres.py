import unittest

from mendel import hemispheres
from .hemispheres import study,worker
from .compass import Arena


class SharedBody(unittest.TestCase):
    def test_validate(self):
        card=hemispheres.write()
        card['orientation']=[1,1]
        with self.assertRaises(ValueError):
            hemispheres.grow(card)

    def test_restart(self):
        config=study()
        arena=Arena('yang',303)
        command=dict(speed=0.,heading=0.)
        samples=[]
        expected=[]
        with worker() as call:
            call(**config,cut={'rebid':True})
            saved=None
            for i in range(90):
                sample=arena.advance(command,.1)
                command=call(sample=sample)
                if saved is not None:
                    samples.append(sample)
                    expected.append(command)
                elif command['speed']:
                    saved=call(save=True)
                    self.assertTrue(all(b['organ']['pending'] for b in saved['brains']))
            self.assertTrue(samples)
            final=call(save=True)
        with worker() as again:
            again(**config,cut={'rebid':True},saved=saved)
            self.assertEqual(expected,[again(sample=x) for x in samples])
            self.assertEqual(final,again(save=True))
