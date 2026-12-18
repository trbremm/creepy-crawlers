"""Regression controls for the curved tree and reused inquiry fixture."""
import json
import subprocess
import unittest
from mendel import curved_inquiry
from .curved_inquiry import run, ROOT
from .question_buds import school


class TestCurved(unittest.TestCase):
    def test_cone(self):
        script = """
        import {geometry} from './volumes/curved_inquiry.mjs';
        import {readFileSync} from 'node:fs';
        const c=JSON.parse(readFileSync(0,'utf8'));
        const nodes=[{angle:0,children:[1,2]}, {parent:0,side:1}, {parent:0,side:-1}];
        const out=[geometry(nodes,c)[0]];
        nodes[0].angle=.24;
        out.push(geometry(nodes,c)[0],geometry(nodes,{...c,cone:50})[0]);
        console.log(JSON.stringify(out));
        """
        raw = subprocess.check_output(['node','--input-type=module','-e',script],
            cwd=ROOT, input=json.dumps(curved_inquiry.write(11)).encode())
        self.assertEqual(json.loads(raw), [[1,2],[-1,-1],[1,2]])

    def test_board(self):
        board = curved_inquiry.grow(curved_inquiry.write(11))
        board['growth']['forks'] = 1
        with self.assertRaises(ValueError):
            run(board, [])

    def test_legacy(self):
        original = json.loads((ROOT/'results/2026-12-18/1739-question-birth.json').read_text())
        self.assertEqual(school(11, 0, True), next(x for x in original
            if x['seed']==11 and x['shift']==0 and x['revisit']))


if __name__ == '__main__':
    unittest.main()
