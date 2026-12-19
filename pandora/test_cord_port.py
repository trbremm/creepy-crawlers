import base64
import unittest
from .bolt_trial import controller
from .compass import Arena


class CordPort(unittest.TestCase):
    def test_both_devices(self):
        self.exercise(False)

    def test_tide(self):
        import os
        if not os.environ.get('COMPASS_TIDE'):
            self.skipTest('Prepare synthetic Tide fields first')
        self.exercise(True)

    def exercise(self,tide):
        for body in ('yin','yang'):
            arena=Arena(body,71)
            command=dict(speed=0.,heading=0.)
            light=dict(panel=body=='yin',peer=[120]*6)
            seen=set()
            with controller(live=True,cord=True,tide=body if tide else None) as step:
                for i in range(100):
                    sample=arena.advance(command,.1)
                    sample.update(light=light,reconnected=i==55)
                    command=step(sample,i)
                    mind=command['mind']
                    if tide:
                        context=(mind['chorus'].get('outcome') or {}).get('context')
                        if context and context['base']!=context['rate']:
                            seen.add('pressure')
                    self.assertEqual(len(mind['fields']),5)
                    for peak,packet in mind['fields']:
                        self.assertGreaterEqual(peak,0)
                        self.assertEqual(len(base64.b64decode(packet)),175)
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
                if tide:
                    self.assertIn('pressure',seen)
                    seen.remove('pressure')
                self.assertEqual(seen,{'drive','vote','return'})
                self.assertEqual(ink['reward'] is not None,body=='yin')
