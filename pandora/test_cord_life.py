from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from .cord_life import checkpoint,load,worker,founder,day,hemispheres
from .compass import Arena


class Nights(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=founder()

    def test_bad_card(self):
        card=hemispheres.lifetime()
        card['night']['rate']=42
        with self.assertRaises(ValueError):
            hemispheres.grow(card)

    def test_disk(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'state.json'
            checkpoint(path,self.c,[1,2],1,'dusk')
            with self.assertRaises(FileExistsError):
                checkpoint(path,self.c,[3,4],1,'dusk')
            self.assertEqual(load(path,self.c,'dusk',1),[1,2])
            for phase,num in [('dawn',1),('dusk',2)]:
                with self.assertRaises(ValueError):
                    load(path,self.c,phase,num)
            path.write_bytes(path.read_bytes().replace(b'"yin":1',b'"yin":2'))
            with self.assertRaises(ValueError):
                load(path,self.c,'dusk')

    def test_address(self):
        with worker(self.c) as w:
            dusk=w(save=True)
        a=dusk[0]['brains'][0]['ears']
        for cell in a['cells']:
            cell.update(visits=1,conductance=[.4]*4)
        a['pressure'][:5]=[.8,.1,.1,.1,1]
        def run(mode):
            with worker(self.c,dusk) as w:
                w(night=mode)
                return w(save=True)
        spread=run('spread')
        live=run('dream')
        self.assertEqual(live[1],dusk[1])
        self.assertEqual(live[0]['brains'][1],dusk[0]['brains'][1])
        def changes(x):
            cells=x[0]['brains'][0]['ears']['cells']
            return [i for i,c in enumerate(cells) if c!=a['cells'][i]]
        self.assertGreater(len(changes(spread)),1)
        self.assertEqual(changes(live),[0])
        self.assertEqual(changes(run('vent')),[])

    def test_night_and_restart(self):
        with worker(self.c) as w:
            day(w,71,140)
            arena=Arena('yin',10)
            cmd=dict(speed=0.,heading=0.)
            for i in range(120):
                sample=arena.advance(cmd,.1)
                sample['t']+=15
                cmd=w(samples=[sample,None])[0]
                if cmd['action']=='ask':
                    break
            before=w(save=True)
            self.assertIsNotNone(before[0]['state']['pending'])
            work=w(night='dream')
            dawn=w(save=True)
            self.assertTrue(all(x>0 for row in work for x in row))
            self.assertIsNone(dawn[0]['state']['pending'])
            for old,new in zip(before,dawn):
                self.assertEqual(old['cord']['local']['predict'],new['cord']['local']['predict'])
                for a,b in zip(old['brains'],new['brains']):
                    self.assertFalse(b['organ']['pending'])
                    self.assertIsNone(b['ears']['pending'])
                    self.assertIsNone(b['local']['last'])
                    self.assertFalse(any(b['ears']['pressure']))
                    self.assertFalse(b['ink']['state']['eligibility'])
                    self.assertEqual(b['ink']['hand'],a['ink']['hand'])
                    self.assertEqual(b['ink']['memory']['w'],a['ink']['memory']['w'])
            expected=day(w,901,70)
            final=w(save=True)
        with worker(self.c,dawn) as resumed:
            self.assertEqual(day(resumed,901,70),expected)
            self.assertEqual(resumed(save=True),final)
