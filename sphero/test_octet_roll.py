"""Offline regression for contact tolerance and the stop path."""
import json
from queue import Queue
from unittest import TestCase
from unittest.mock import patch
from . import octet_roll as roll


class TestShoebox(TestCase):
    def test_isolated_peak(self):
        with patch.object(roll.time,"monotonic",return_value=1):
            def sample(x,prev):
                return roll.check(1,.9,dict(velocity=dict(x=x,y=0)),[],Queue(),
                                  explore=True,previous_speed=prev)
            sample(24.28,.031)
            sample(3,.2428)
            with self.assertRaises(RuntimeError):
                sample(24.28,.23)
            with self.assertRaises(RuntimeError):
                sample(30.1,0.)

    def test_recorded_contact(self):
        rows = (roll.SOURCE.parents[1]/"octet-physical.jsonl").read_text().splitlines()
        samples = [r for r in map(json.loads,rows) if r["event"]=="sample"]
        last = None
        with patch.object(roll.time,"monotonic",return_value=0) as clock:
            for r in samples:
                ts=r['ts']
                clock.return_value=ts+.01
                roll.check(ts,last,r['raw'],r['events'],Queue(),explore=True)
                last=ts
            self.assertTrue(any(e['event']=='collision_detected' for e in r['events']))
            with self.assertRaises(RuntimeError):
                roll.check(ts,None,r['raw'],r['events'],Queue())
            alerts=Queue()
            alerts.put('low')
            for x,events,q in [(float("nan"),[],Queue()),(31,[],Queue()),
                               (0,[dict(event='gyro_max')],Queue()),(0,[],alerts)]:
                with self.assertRaises(RuntimeError):
                    roll.check(ts,None,dict(velocity=dict(x=x,y=0)),events,q,explore=True)
            with self.assertRaises(TimeoutError):
                roll.check(ts,ts-.4,r['raw'],[],Queue(),explore=True)
            clock.return_value=ts+.4
            with self.assertRaises(RuntimeError):
                roll.check(ts,None,r['raw'],[],Queue(),explore=True)
