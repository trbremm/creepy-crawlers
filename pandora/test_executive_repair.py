"""Physics, restart and disconnection checks for the two-latch school."""
import json
import subprocess
import sys
import unittest

from mendel.motor_branch import write, grow
from .executive_repair import PATHS, Cart
from .repair_audit import adapt_counts, audit, control, load

# Import only the interpreter, volume, fixture and standard library.
# No live calls, genome writer assistance, stored answers or scoring in action selection.
CHILD = """
import sys, json, random, types, itertools, argparse
from pathlib import Path
root = Path.cwd()
sys.path.insert(0,str(root))
allowed = {root/p for p in (
    'mendel/motor_branch.py','mendel/branch_field.py',
    'volumes/motor_branch.py','volumes/branch_field.py',
    'pandora/branch_school.py','pandora/executive_repair.py',
    'pandora/__init__.py','volumes/__init__.py','mendel/__init__.py')}
attempts = []
def audit(event,args):
    if (event.startswith(('socket.','subprocess.','ctypes.')) or event=='os.system'
            or (event=='open' and Path(args[0]) not in allowed)):
        attempts.append(event)
        raise RuntimeError(event)
sys.addaudithook(audit)
for name in ('mendel','volumes','pandora'):
    package=types.ModuleType(name)
    package.__path__=[]
    sys.modules[name]=package
for name in ('mendel.branch_field','mendel.motor_branch','volumes.branch_field',
             'volumes.motor_branch','pandora.branch_school','pandora.executive_repair'):
    path=root/(name.replace('.','/')+'.py')
    module=types.ModuleType(name)
    module.__package__=name.split('.')[0]
    module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__)
from pandora.executive_repair import develop, lifetime, exam
from volumes.motor_branch import MotorBranch
job=json.load(sys.stdin)
brain=MotorBranch.restore(job['state']) if job['state'] else develop(job['row'],0)
for seed,n,*errors in job['steps']:
    lifetime(brain,seed,n,errors=errors[0] if errors else 1)
print(json.dumps([brain.checkpoint(),exam(brain),attempts]))
"""


class Repair(unittest.TestCase):
    def test_disconnect(self):
        row = next(r for r in json.loads(PATHS.read_bytes()) if r['seed'] == 241)

        def child(steps, state=None):
            data = json.dumps(dict(row=row, steps=steps, state=state))
            raw = subprocess.check_output([sys.executable,'-I','-B','-S',
                '-c',CHILD],
                input=data, text=True, cwd=PATHS.parents[1])
            saved, scores, attempts = json.loads(raw)
            self.assertFalse(attempts)
            return saved, scores

        a, b = (241,800), (2222,16)
        state, result = child([a])
        reference = next(r for r in load('direct')['rows'] if r['seed']==241)
        self.assertEqual(result, reference['trained'])
        self.assertEqual(state, load('brain-241'))
        self.assertEqual(child([], state), (state,result))
        self.assertEqual(child([b],state), child([a,b]))

        row = next(r for r in json.loads(PATHS.read_bytes()) if r['seed']==259)
        old, before = child([(259,800)])
        new, after = child([(2259,800,4)],old)
        self.assertEqual(child([(259,800),(2259,800,4)]), (new,after))
        probe = next(r for r in load('occasional') if r['seed']==259)
        for label, recorded in [('before',before),('changed',after)]:
            self.assertEqual([s['actions'] for s in recorded['starts']],
                             probe[label]['actions'])

    def test_motor_and_contact(self):
        c = Cart(1,2)
        c.step(1)
        self.assertEqual((c.mask,c.sense()),(3,(0,0,0,0)))
        c.step(2)
        self.assertEqual(c.sense(),(0,0,1,1))
        self.assertEqual(c.step(3),(-1.,True))
        self.assertFalse(c.moved)

    def test_bounded_genome(self):
        for bad in [dict(write(), repair=[2,0,3]), dict(write(),spread=2),
                    dict(write(),rate=float('nan'))]:
            with self.assertRaises(ValueError):
                grow(bad,[],5)

    def test_controls(self):
        self.assertEqual(json.loads(json.dumps(control())), load('audit')['controls'])
        for name in ('adapt','occasional'):
            self.assertEqual(adapt_counts(name),load('audit')[name])
        for name in ('first','repeat','direct','sham','sham_direct'):
            self.assertEqual(audit(load(name)['rows']),load('audit')[name])
            for row in load(name)['rows']:
                self.assertFalse(any(row['cold']['forks']['intact']['exact']))
                self.assertFalse(any(row['trained']['forks']['motor']['moved']))
                for s in row['trained']['starts']:
                    if s['recovered']:
                        self.assertTrue(s['mistake'] and s['moved'])
