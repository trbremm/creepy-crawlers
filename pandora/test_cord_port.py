import unittest
from .bolt_trial import controller
from .compass import Arena


class CordPort(unittest.TestCase):
    def test_both_devices(self):
        for body in ('yin','yang'):
            arena=Arena(body,71)
            command=dict(speed=0.,heading=0.)
            light=dict(panel=body=='yin',peer=[120]*6)
            seen=set()
            with controller(live=True,cord=True) as step:
                for i in range(100):
                    sample=arena.advance(command,.1)
                    sample.update(light=light,reconnected=i==55)
                    command=step(sample,i)
                    mind=command['mind']
                    ink=mind['ink']
                    self.assertTrue(ink['peer'] and mind['other']['ink']['peer'])
                    for k in ('line','color','rgb'):
                        self.assertEqual(ink[k],[(x+y+1)//2 for x,y in zip(
                            mind['firstInk'][k],mind['other']['ink'][k])])
                    light.update(own=ink['rgb'],ack=ink['id'],displayed=ink['line'])
                    if command['speed']:
                        seen.add('drive')
                    if mind['vote']:
                        seen.add('vote')
                    if mind['wave']['error'] and mind['other']['chorus']['complete']:
                        seen.add('return')
                self.assertEqual(seen,{'drive','vote','return'})
                self.assertEqual(ink['reward'] is not None,body=='yin')
