"""Flow controls on synthetic tissue and the real 214 branch paths."""
import json
import subprocess
import sys
import unittest

from mendel.branch_field import flow, flowing, grow, grow_priority, write
from volumes.branch_field import Field, PriorityField
from pandora.flow_school import SOURCE, board, run
from pandora.priority_school import train, trials
from pandora.test_priority_school import PROGRAM, ROOT


class FlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row = board()

    def test_mass_and_restart(self):
        for drift, diffusion in ((.7,.3),(-1.,0.),(0.,1.)):
            field = grow(dict(write(),flow=flow(drift,diffusion,.1)), self.row['ports'])
            train(self.row,field)
            f = field.flow
            f.release(SOURCE,0)
            f.release(SOURCE,7,3.)
            taken = [0.,0.]
            for t in range(24):
                if t == 5:
                    clone = Field.restore(json.loads(json.dumps(field.checkpoint())))
                absorbed = f.tick()
                if t >= 5:
                    self.assertEqual(absorbed, clone.flow.tick())
                    self.assertEqual(f.mobile, clone.flow.mobile)
                for j, species in enumerate((0,7)):
                    taken[j] += sum(v for (_,s),v in absorbed.items() if s == species)
                    free = sum(v for (_,s),v in f.mobile.items() if s == species)
                    self.assertAlmostEqual(free+taken[j],(1.,3.)[j],places=12)
                self.assertTrue(all(v>0 and p in field.tissue for (p,s),v in f.mobile.items()))

    def test_wall_and_growth(self):
        origin = (0,0,0)
        field = grow(dict(write(), flow=flow(1.,0.,0.)), [origin,(0,1,0),(0,0,1),(0,1,1)])
        field.develop(origin,[])
        f = field.flow
        f.release(origin,3)
        f.tick()
        self.assertEqual(f.mobile,{(origin,3):1.})
        field.develop(origin,[0,0,0])
        field.develop(origin,[2])
        field.develop(origin,[0])
        f.tick()
        self.assertEqual(f.mobile,{((1,0,0),3):2/3, ((0,1,0),3):1/3})

    def test_invalid(self):
        for options in (dict(uptake=True),dict(diffusion=-.1),dict(drift=float('nan')),
                        dict(drift=-.9,diffusion=.2)):
            with self.assertRaises(ValueError):
                grow_priority(flowing(**options), self.row['ports'])
        net = grow_priority(flowing(),self.row['ports'])
        state = net.checkpoint()
        state['card']['flow']['drift'] = 0.
        with self.assertRaises(ValueError):
            PriorityField.restore(state)
        self.assertEqual(net.field.flow.spec['drift'],.75)

    def test_recorded_interventions(self):
        evidence = json.loads((ROOT/'pandora/results/valves/flow.json').read_bytes())
        for name, result in evidence.items():
            opts = result.pop('options')
            self.assertEqual(result,run(self.row,**opts))
            self.assertEqual(result['replies'][0],[-1] if name in ('forward','slow','diffuse') else [])

    def test_hive_off(self):
        net = grow_priority(flowing(),self.row['ports'])
        train(self.row,net.field)
        _,_,bg,old,new,gap,a,b,_ = trials(self.row,0)[1]
        frames = []
        for t in range(max(len(a),gap+len(b))+6):
            active = ([a[t]] if t < len(a) else []) + ([b[t-gap]] if gap <= t < gap+len(b) else [])
            frames.append((old if t == 0 else new if t == gap else None, active))

        def advance(state, pulse, stimuli):
            args = dict(state=state, pulse=pulse, bg=bg, frames=stimuli)
            data = subprocess.check_output([sys.executable,'-I','-B','-S','-c',PROGRAM],
                                           cwd=ROOT, input=json.dumps(args), text=True)
            after, events, attempts = json.loads(data)
            self.assertFalse(attempts)
            return after, events

        pending, events = advance(net.checkpoint(),None,frames)
        self.assertEqual(events,[-1])
        self.assertTrue(pending['trace']['base']['field']['mobile'])
        self.assertTrue(pending['tags'])
        mid, _ = advance(net.checkpoint(),None,frames[:24])
        rest = frames[24:]
        rest[0] = new, rest[0][1]  # restore the externally held bias
        self.assertEqual(advance(mid,None,rest)[0],pending)
        self.assertEqual(advance(pending,1,frames)[1],[-1])
        learned, events = advance(pending,-1,frames)
        self.assertEqual(events,[-1,-1])
        self.assertEqual(advance(learned,0,frames)[1],events)
