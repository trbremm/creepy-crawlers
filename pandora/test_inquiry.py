"""Local interventions on the uncertainty pathway and the saved panel."""
import json
import subprocess
import unittest
from mendel import inquiry
from .chronos import ROOT


class Inquiry(unittest.TestCase):
    def test_scope(self):
        card=inquiry.write()
        card['reverse']=1
        with self.assertRaises(ValueError):
            inquiry.grow(card)

    def test_branch_and_resume(self):
        # A controlled initial velocity on the receptive face isolates
        # the physical path to the small motor contact.
        code="""
        import {readFileSync} from 'node:fs';
        import {develop} from './volumes/inquiry.mjs';
        const {board,save,site}=JSON.parse(readFileSync(0,'utf8'));
        const organ=develop(board,save);
        const zero=Array(8).fill(0);
        const motor=organ.step(zero.concat(zero),zero,zero).motorOut;
        const next=organ.save();
        if(site!==null)next.field.v[board.leaf.inputs[site]]=1;
        console.log(JSON.stringify({next,motor}));
        """
        board=inquiry.grow(inquiry.write())
        def tick(save=None,site=None):
            data=json.dumps(dict(board=board,save=save,site=site))
            return json.loads(subprocess.check_output(
                ['node','--permission','--allow-fs-read=volumes','--input-type=module','-e',code],
                cwd=ROOT,input=data.encode()))
        for k in (0,5):
            first=tick(site=k)
            second=tick(first['next'])
            self.assertFalse(any(second['motor']))
            expected=[0]*8
            expected[k]=-.2
            self.assertEqual(tick(second['next'])['motor'],expected)
        self.assertFalse(any(tick(tick()['next'])['motor']))

    def test_controls(self):
        rows=json.loads((ROOT/'fusion/inquiry/held.json').read_bytes())
        self.assertEqual([r['seed'] for r in rows],[601,607,613,701,709,719])
        for r in rows:
            self.assertEqual(r['lags'],r['estimates'])
            worlds=r['results']
            self.assertFalse(worlds['healthy']['live']['probes'])
            for name in ('loss','substitute','all'):
                arms=worlds[name]
                a=arms['live']
                self.assertTrue(a['probes'])
                self.assertEqual(a['probes'],arms['cut']['probes'])
                self.assertEqual(a['motionHash'],arms['cut']['motionHash'])
                self.assertNotEqual(a['motionHash'],arms['off']['motionHash'])
                self.assertEqual(a['unverified'],arms['cut']['reports'])
                self.assertEqual(sorted(k for t,k in a['probes']),
                                 sorted(k for t,k in arms['replay']['probes']))
            self.assertEqual(worlds['substitute']['live']['motionHash'],
                             worlds['all']['live']['motionHash'])
