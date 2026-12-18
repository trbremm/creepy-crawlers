"""Offline sensor isolation, frame transport and cross-process recall."""
import json
import subprocess
import unittest
from mendel import value
from .bolt_trial import experience
from .chronos import ROOT


def sample(i):
    return dict(t=i/10,position=[0,0],velocity=[0,0],
                attitude=dict(pitch=0,roll=0,yaw=0),
                accelerometer=dict(x=0,y=0,z=1),gyroscope=dict(x=0,y=0,z=0))


class Confluence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board=value.grow(value.write('bolt-chorus'))
        cls.practice=experience(cls.board)

    def replay(self,rows,state=None,**cut):
        program="""
        import {create} from './volumes/bolt-value.mjs';
        import {readFileSync} from 'node:fs';
        const {board,practice,rows,state,cut}=JSON.parse(readFileSync(0,'utf8'));
        const organ=create(board,practice,state??undefined,cut);
        const steps=rows.map(s=>organ.step(s));
        console.log(JSON.stringify({steps,state:organ.save()}));
        """
        data=dict(board=self.board,practice=self.practice,rows=rows,state=state,cut=cut)
        return json.loads(subprocess.check_output(
            ['node','--input-type=module','-e',program],cwd=ROOT,input=json.dumps(data).encode()))

    def test_genome(self):
        card=value.write('bolt-chorus')
        card['ears']['motor']['angles'][0]=2
        with self.assertRaises(ValueError):
            value.grow(card)

    def test_cross_process(self):
        rows=[sample(i) for i in range(41)]
        for row in rows:
            row['gyroscope']['z']=60
        whole=self.replay(rows)
        first=self.replay(rows[:17])
        self.assertIsNotNone(first['state']['ears']['pending'])
        again=self.replay(rows[17:],first['state'])
        self.assertEqual(whole['steps'],first['steps']+again['steps'])
        self.assertEqual(whole['state'],again['state'])
        self.assertGreater(len({r['heading'] for r in whole['steps'] if r['speed']}),1)
        frozen=self.replay(rows,write=True)
        self.assertEqual(len({r['heading'] for r in frozen['steps'] if r['speed']}),1)

    def test_axes_and_gap(self):
        rows=[sample(i) for i in range(3)]
        rows[1]['accelerometer'].update(x=.4,y=-.4,z=1.4)
        rows[1]['gyroscope'].update(x=-144,y=144,z=-144)
        rows[2]['t']=1
        a,b=self.replay(rows)['steps'][1:]
        values=a['mind']['chorus']['delta']
        for v,sign in zip(values,[1,-1,1,-1,1,-1]):
            self.assertGreater(v*sign,0)
        self.assertFalse(b['mind']['chorus']['complete'])
        self.assertEqual(b['mind']['chorus']['integral'],[0]*6)
        rows=[sample(i) for i in range(16)]
        for row in rows:
            del row['gyroscope']
        result=self.replay(rows)
        self.assertFalse(any(c['visits'] for c in result['state']['ears']['cells']))

    def test_transport(self):
        rows=[sample(i) for i in range(5)]
        rows[1]['accelerometer']['y']=-.4
        for r in rows[2:]:
            r['gyroscope']['z']=300
        def final(**cut):
            return self.replay(rows,**cut)['steps'][-1]['mind']['impulse']
        positive=final()
        neutral=final(transport=True)
        for r in rows[2:]:
            r['gyroscope']['z']=-300
        negative=final()
        self.assertGreater(neutral['axial'],.1)
        self.assertAlmostEqual(neutral['lateral'],0,places=7)
        self.assertLess(positive['lateral'],-.1)
        self.assertGreater(negative['lateral'],.1)
        self.assertLess(abs(positive['axial']),.5*neutral['axial'])
