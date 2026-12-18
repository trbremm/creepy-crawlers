import json
import math
import subprocess
import unittest

from mendel import value
from .compass import Arena, PROFILES, encode
from .chronos import ROOT
from . import test_chronos_confluence as old


class Compass(unittest.TestCase):
    replay=old.Confluence.replay

    @classmethod
    def setUpClass(cls):
        cls.board=value.grow(value.write('bolt-compass'))
        cls.practice=old.experience(cls.board)

    def test_entire_circle(self):
        program="""
        import {motion} from './volumes/chorus-motion.mjs';
        import {readFileSync} from 'node:fs';
        const {ears,leaf}=JSON.parse(readFileSync(0,'utf8'));
        const state=motion(ears,leaf).save(),angles=[];
        for(let i=0;i<360;i++){
          const a=i*Math.PI/180;
          state.phase=[Math.cos(a),Math.sin(a)];
          const m=motion(ears,leaf,state);
          m.ask(0,[0,0]);
          angles.push(m.heading());
        }
        console.log(JSON.stringify(angles));
        """
        angles=json.loads(subprocess.check_output(
            ['node','--input-type=module','-e',program],cwd=ROOT,input=json.dumps(self.board).encode()))
        encoded=[encode(dict(speed=1.275,heading=a),200,0,0,cap=255)[:2] for a in angles]
        self.assertEqual(encoded,[(255,-i%360) for i in range(360)])

    def test_physical_response(self):
        # Second-half locator medians after a full roll. Held separate
        # from fitting the first-half profiles. Only an approximate check.
        later={'yin':[0,0,.017,.039,.042,.030],'yang':[0,0,.020,.050,.050,.050]}
        for body in PROFILES:
            for degree in (0,37,90,180,254,359):
                a=Arena(body,1)
                u=math.radians(degree)
                for i,expected in enumerate(later[body]):
                    r=a.advance(dict(speed=1.275 if i<2 else 0,heading=u),.1,noise=False)
                    x,y=r['position']
                    self.assertAlmostEqual(x*math.cos(u)+y*math.sin(u),expected,delta=.011)
                    self.assertAlmostEqual(y*math.cos(u)-x*math.sin(u),0)
                    if degree==90:
                        self.assertAlmostEqual(r['attitude']['yaw'],[0,25,85,90,90,90][i],delta=6)

    def test_recall_restart(self):
        rows=[old.sample(i) for i in range(120)]
        for i,r in enumerate(rows):
            r['position']=[.05,.02] if i>=9 else [0,0]
        whole=self.replay(rows)
        first=self.replay(rows[:8])
        again=self.replay(rows[8:],first['state'])
        self.assertEqual(whole['steps'][8:],again['steps'])
        self.assertEqual(whole['state'],again['state'])
        def moves(result):
            return [r['heading'] for r in result['steps'] if r['mind']['action']=='ask']
        self.assertNotEqual(moves(whole),moves(self.replay(rows,read=True)))
        self.assertTrue(any(math.cos(h)<-.7 for h in moves(whole)))

    def test_ink_and_relink(self):
        rows=[old.sample(i) for i in range(50)]
        for r in rows[9:20]:
            r['gyroscope']['z']=160
            r['accelerometer']['x']=.3
        rows[8]['reconnected']=True
        for r in rows[8:]:
            r['t']+=7
        before=self.replay(rows[:8])['state']
        after=self.replay(rows[8:9],before)['state']
        self.assertTrue(before['organ']['pending'])
        self.assertFalse(after['organ']['pending'])
        self.assertIsNone(after['ears']['pending'])
        self.assertEqual(before['ears']['cells'],after['ears']['cells'])
        a,b=self.replay(rows),self.replay(rows,dark=True)
        for key in ('local','ears','organ','impulse'):
            self.assertEqual(a['state'][key],b['state'][key])
        ink=[s['mind']['ink'] for s in a['steps']]
        for key in ('rgb','line','color'):
            self.assertGreater(len({tuple(i[key]) for i in ink}),3)
            self.assertTrue(all(0<=v<=(7 if key=='line' else 255) for i in ink for v in i[key]))
        self.assertTrue(all(not any(s['mind']['ink']['rgb']) for s in b['steps']))

    def test_dialogue(self):
        study=json.loads(subprocess.check_output(['node','pandora/compass_dialogue.mjs'],
                         cwd=ROOT,input=json.dumps(self.board['ink']).encode()))
        self.assertGreater(study['live']['mean'],study['muted']['mean'])
        self.assertGreater(study['strong']['mean'],study['live']['mean'])
        self.assertLess(study['timed'],study['shifted'])
        self.assertLess(study['timed'],study['frozen'])
        self.assertLess(study['reverse']['mean'],-.8)
        self.assertEqual(study['muted']['updates'],0)
        self.assertLess(study['muted']['mean'],0)
        self.assertEqual(*study['deaf'])
        for key in ('reply','back'):
            self.assertNotEqual(*(r[key] for r in study['linked']))

    def test_return(self):
        rows=[old.sample(i) for i in range(120)]
        for i,r in enumerate(rows):
            r['light']=dict(peer=([255,0,180,0,0,0] if (i//4)%2 else [0,220,0,0,0,255]),
                            own=[10]*6,panel=True,ack=max(0,i-1))
        a=self.replay(rows)
        b=self.replay(rows,isolate=True)
        self.assertNotEqual(a['state']['ink']['state']['drive'],b['state']['ink']['state']['drive'])
        first=self.replay(rows[:55])
        self.assertEqual(self.replay(rows[55:],first['state'])['state'],a['state'])
