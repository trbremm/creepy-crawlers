"""Offline checks for the direct BOLT editor, worker and trace reader."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from pandora.bolt import compile_goal, snapshot
from sphero import hardware
from sphero.check_hardware import Fixture, raw


class BoltTests(unittest.TestCase):
    def test_light_replay(self):
        from sphero.check_operation import trace
        rows = trace("pulse")
        samples = [r for r in rows if r["event"] == "sample"]
        for r,v in zip(samples,[0,62.75,-1,True,"1"]):
            r["raw"]["ambient_light"]={"ambient_light":v}
        log = b"".join(json.dumps(r).encode()+b"\n" for r in rows)
        frames = snapshot(Path("fixture"),saved=log)["frames"]
        self.assertEqual([r["light"] for r in frames[:6]],[0,62.75,None,None,None,None])

    def test_light_profile_is_scoped(self):
        from sphero import light
        before=hardware.SENSORS
        with patch("sys.argv",["light","observe"]),patch.object(hardware,"main",side_effect=lambda: self.assertEqual(hardware.SENSORS,(*before,"ambient_light"))):
            light.main()
        self.assertEqual(before,hardware.SENSORS)

    def test_goal_matrix(self):
        for goal in ('patrol','reach','return'):
            for distance in (5,50):
                for period in (8,12,16):
                    for power in (1,30):
                        board=compile_goal(dict(goal=goal,distance=distance,period=period,power=power))
                        self.assertEqual(len(board['payload']['cases'][0]['checks']),8)
        for key,bad in [('goal','run'),('distance',0),('period',7),('power',31),('power',True)]:
            data=dict(goal='return',distance=20,period=8,power=10)
            data[key]=bad
            with self.assertRaises(ValueError):
                compile_goal(data)

    def test_worker_trace(self):
        with TemporaryDirectory() as folder:
            artifact=Path(folder)/'controller.json'
            log=Path(folder)/'run.jsonl'
            board=compile_goal(dict(goal='return',distance=20,period=8,power=18))
            artifact.write_text(json.dumps(board))
            self.assertEqual(snapshot(log)['status'],'waiting')
            fixture=Fixture([(100+i*.01,raw(0,y)) for i,y in enumerate([0,-1,20,21,0,0,0,0,0,-1])])
            fixture.toy.set_stabilization=lambda _:None
            fixture.toy.set_raw_motors=lambda *args:fixture.calls.append(args)
            args=SimpleNamespace(seconds=2,mode='deploy',motor_limit=10)
            # Replace only the toy queue. The JS worker still receives normal replies.
            take=hardware.take
            def receive(queue,timeout):
                if queue.maxsize==1:
                    return fixture.packet(queue,timeout)
                return take(queue,timeout)
            # Restoring all of os.environ drops empty Git config values on Windows.
            key = 'BOLT_ROBOT_ARTIFACT'
            if key in os.environ:
                self.addCleanup(os.environ.__setitem__, key, os.environ[key])
            else:
                self.addCleanup(os.environ.pop, key, None)
            os.environ[key] = str(artifact)
            with hardware.worker('pandora/bolt-controller.mjs','deploy') as step, \
                 log.open('x') as out, patch.object(hardware,'take',side_effect=receive), \
                 patch.object(hardware.time,'monotonic',return_value=100.1):
                hardware.emit(out,dict(event='session',mode='deploy',address='private'))
                with self.assertRaisesRegex(TimeoutError,'fixture stream ended'):
                    hardware.run_body(fixture.open(),args,out,step)
            data=snapshot(log)
            self.assertEqual(data['status'],'ended')
            self.assertNotIn('private',json.dumps(data))
            frames=data['frames']
            self.assertEqual(len(frames),10)
            self.assertFalse(frames[1]['mind']['done'])
            self.assertFalse(frames[2]['mind']['reverse'])
            self.assertTrue(frames[3]['mind']['reverse'])
            self.assertEqual(frames[8]['left'],-18)
            self.assertEqual(frames[8]['applied']['left'],-10)
            self.assertTrue(frames[9]['mind']['done'])
            self.assertEqual(fixture.calls[-2],(0,0,0,0))
            with log.open('a') as out:
                out.write('{"event":')
            self.assertEqual(snapshot(log),data)

