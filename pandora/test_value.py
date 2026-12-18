"""Synthetic BOLT transport and budget tests, with no Bluetooth calls."""
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from mendel import value
from sphero import hardware
from sphero.check_hardware import Fixture,raw
from . import bolt_trial as trial
from .chronos import ROOT


def fixture(mobile=True,stale=False):
    f=Fixture([])
    trace=StringIO()
    now=[100.]
    speed=[0.]
    def packet(queue,timeout):
        if stale and now[0]>100.75:
            raise TimeoutError('stale fixture')
        moving=next((x[0]=='roll' for x in reversed(f.calls) if x[0] in ('roll','stop')),False)
        speed[0]+=.45*((10 if mobile and moving else 0)-speed[0])
        now[0]+=.1
        return now[0],raw(0,speed[0])
    with trial.controller() as step,patch.object(hardware.time,'monotonic',side_effect=lambda:now[0]),patch.object(hardware,'take',side_effect=lambda q,t:packet(q,t) if q.maxsize==1 else q.get(timeout=t)):
        try:
            hardware.run_body(f.open(),trial.host_args(),trace,step)
        except TimeoutError:
            if not stale:
                raise
            if 'stop' not in [x[0] for x in f.calls[-2:]]:
                raise AssertionError('missing final stop')
            raise
    return f.calls,[json.loads(line) for line in trace.getvalue().splitlines()]


class Budget(unittest.TestCase):
    def test_scope(self):
        card=value.write('bolt')
        card['budget']=20
        with self.assertRaises(ValueError):
            value.grow(card)

    def test_evidence(self):
        for name in ('held','stress'):
            rows=json.loads((ROOT/f'fusion/value/{name}.json').read_bytes())
            for r in rows:
                for world,arms in r['results'].items():
                    for arm,row in arms.items():
                        self.assertLessEqual(len(row['probes']),2 if arm=='two' else 4)
                self.assertEqual(r['results']['healthy']['live']['probes'],[])
                self.assertGreater(r['results']['all']['live']['score']['errors'],0)
                if name=='stress':
                    self.assertGreater(r['results']['substitute']['live']['score']['unknown'],0)

    def test_reverse_practice(self):
        for pattern,expected in [('intermittent',[3,1]),('reverse',[1,3]),('symmetric',[3,3])]:
            self.assertEqual([len(trial.summary(trial.demo(gain,pattern=pattern))['asks'])
                              for gain in (0,1)],expected)

    def test_port(self):
        for mobile,count in [(True,1),(False,3)]:
            calls,records=fixture(mobile)
            rolls=[c for c in calls if c[0]=='roll']
            self.assertEqual(len(rolls),count)
            self.assertTrue(all(c[2]==20 for c in rolls))
            self.assertEqual(records[-1]['event'],'stop')
            with TemporaryDirectory() as d:
                p=Path(d)/'fake.jsonl'
                p.write_text('\n'.join(map(json.dumps,records)))
                self.assertEqual(trial.review(p)['observed'],[mobile]*count)

    def test_video_control(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'fake.jsonl'
            c=Path(d)/'track.json'
            p.write_text(json.dumps(dict(event='finished')))
            for shift,expected in [(1,False),(8,True)]:
                c.write_text(json.dumps(dict(idle=[[0,0],[1,0]]*3,response=[[shift,0]]*3)))
                self.assertEqual(trial.review(p,c)['video']['moved'],expected)

    def test_stale(self):
        with self.assertRaises(TimeoutError):
            fixture(stale=True)

    def test_live_positive_memory(self):
        requests=[]
        moving=False
        with trial.controller(live=True,cancel=lambda:False) as step:
            for i in range(260):
                row=step(dict(t=i/10,velocity=[.35 if moving else 0,0]),i)
                moving=bool(row['speed'])
                if row['mind']['action']=='ask':
                    requests.append(i)
        self.assertEqual([i for i in requests if i<50],[6])
        self.assertGreaterEqual(len(requests),3)

    def test_launcher(self):
        try:
            from spherov2.toy.bolt import BOLT
            from spherov2 import scanner
        except ImportError:
            self.skipTest("Run with the BOLT environment to test scanner selection")
        from unittest.mock import Mock
        import os
        fake=Mock(spec=BOLT)
        fake.name='synthetic'
        fake.address='fake'
        with patch.object(scanner,'find_toys',return_value=[fake]),patch.object(
                trial,'run_selected') as run:
            trial.physical(None)
            run.assert_called_once_with(fake)
        from threading import Event
        stop=Event()
        rows=[]
        f=Fixture([])
        now=[100.]
        def packet(q,t):
            if q.maxsize!=1:
                return q.get(timeout=t)
            now[0]+=.1
            if 104<now[0]<105:
                raise TimeoutError('missing packet')
            if now[0]>116:
                stop.set()
            return now[0],raw(0,0)
        with TemporaryDirectory() as d,patch.dict(os.environ,LOCALAPPDATA=d),patch.object(
                scanner,'find_toys',return_value=[fake]),patch.object(
                hardware,'connected',return_value=f.open()),patch.object(
                hardware.time,'monotonic',side_effect=lambda:now[0]),patch.object(
                hardware,'take',side_effect=packet):
            result=trial.run_selected(fake,stop,rows.append,lambda:255 if now[0]<110 else 137)
            self.assertTrue(result['stopped'] and result['finished'])
            self.assertGreater(sum(r['action']=='ask' for r in rows),3)
            self.assertGreater(rows[-1]['t'],15)
            self.assertEqual({c[2] for c in f.calls if c[0]=='roll'},{137,255})
            self.assertEqual(f.calls[-2][0],'stop')
