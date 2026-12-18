"""Audit disconnection using the repair school's isolated interpreter."""
import json
import subprocess
import sys
import unittest
from .scaffold_cart import OUT, PATHS, exam, prepare, block
from .scaffold_audit import rows, score, reoffer
from .test_executive_repair import CHILD

PROGRAM = CHILD.split('job=json.load')[0].replace(
    "'pandora/__init__.py'", "'pandora/scaffold_cart.py'").replace(
    "'pandora.executive_repair'):", "'pandora.executive_repair','pandora.scaffold_cart'):") + """
from pandora.scaffold_cart import prepare, block, exam
job=json.load(sys.stdin)
brain=MotorBranch.restore(job['state']) if job['state'] else prepare(job['row'])
reports=[]
for seed,reverse,arm,n in job['steps']:
    reports.append(block(brain,seed,reverse,arm,n))
print(json.dumps([brain.checkpoint(),reports,attempts]))
"""


class Scaffold(unittest.TestCase):
    def test_isolation(self):
        row=next(r for r in json.loads(PATHS.read_bytes()) if r['seed']==237)

        def run(steps,state=None):
            data=json.dumps(dict(row=row,state=state,steps=steps))
            result=subprocess.check_output([sys.executable,'-I','-B','-S','-c',PROGRAM],
                                            input=data,text=True,cwd=PATHS.parents[1])
            saved,scores,attempts=json.loads(result)
            self.assertEqual(attempts,[])
            return saved,scores

        a,b=(5237,False,'fade',256),(6237,True,'request',128)
        saved,first=run([a])
        self.assertEqual(first[0],next(rows(237,238))['twins'][0]['fade'])
        final,second=run([b],saved)
        self.assertEqual(run([a,b]),(final,first+second))
        self.assertEqual(second[0],json.loads((OUT/'return-237.json').read_bytes())[0]['reverse'])

    def test_summary(self):
        data=list(rows())
        summary=json.loads((OUT/'summary.json').read_bytes())
        self.assertEqual(summary['all'],score(data))
        self.assertEqual(summary['reoffer'],reoffer(data))
        for row in data:
            for t in row['twins']:
                self.assertEqual(t['permanent']['trace'][:8],t['fade']['trace'][:8])
                self.assertEqual(t['none']['cut'],t['none']['live'])

    def test_lamp_and_touch(self):
        row=next(r for r in json.loads(PATHS.read_bytes()) if r['seed']==237)
        net=prepare(row)
        block(net,5237,True,'request')
        state=net.checkpoint()
        self.assertEqual(exam(net,True,'none')['paths'],['02222222','12222222'])
        self.assertEqual(exam(net,True,'after')['paths'],['023','123'])
        self.assertEqual(exam(net,False,'after')['first'],0)
        self.assertEqual(state,net.checkpoint())

    def test_return(self):
        records=[r for seed in (237,245,253)
                 for r in json.loads((OUT/f'borrow-{seed}.json').read_bytes())]
        for change, expected in [(0,(13,13,5)),(1,(26,0,0))]:
            group=[r for r in records if r['change']==change]
            self.assertEqual(len(group),28)
            self.assertEqual((sum(r['rescued'] for r in group),
                              sum(r['released'] for r in group),
                              sum(r['rescued'] and r['released'] for r in group)),expected)
