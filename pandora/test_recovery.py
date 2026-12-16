"""Run the real live volume workers against delayed Bluetooth fixtures."""
from io import StringIO
import json
from pathlib import Path
from queue import Empty
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch, MagicMock

from sphero import hardware, roam
from sphero.check_hardware import Fixture, raw
from . import yang_roll, yang
from .bolt_catalogue import branch
from .roam import rows,SOURCE


class Recovery(unittest.TestCase):
    def test_yin(self):
        toy=MagicMock()
        data=rows(SOURCE)
        times=iter([i/10 for i in range(10)]+[1.223,1.223,1.35,None,2.4,2.5,None])
        clock=[100.]
        running=[True]
        def frame():
            stamp=next(times)
            if stamp is None:
                if clock[0]>=102.5:
                    running[0]=False
                raise Empty
            clock[0]=100+stamp
            return clock[0],data[2]['raw'],[]
        with TemporaryDirectory() as tmp,patch.object(roam,'time') as timer,patch.object(roam,'infrared',return_value=None):
            timer.monotonic.side_effect=lambda:clock[0]
            core,board,parent,folder=branch("spark",Path(tmp))
            folder.mkdir()
            with roam.brain(core=core) as call:
                call(dict(board=board),10)
                def delayed(q):
                    result=call(q)
                    if clock[0]==101.35:
                        clock[0]+=.3
                    return result
                roam.explore(toy,frame,delayed,data[1],roam.Queue(),folder,board,parent,
                             lambda *args:running[0],continuous=True)
            frames=rows(folder/'window-01.jsonl')[1:]
            self.assertEqual(len(frames),14)
            self.assertTrue(all(r['mode']=='open' for r in frames[8:]))
            self.assertAlmostEqual(frames[-1]['sample']['t'],1.55)
            self.assertTrue(frames[-1]['motor'])
            self.assertEqual(toy.drive_control.roll_stop.call_count,1)
            self.assertIsNotNone(branch("spark",Path(tmp))[2]["state"])

    def test_yang(self):
        times=iter([i/10 for i in range(10)]+[1.223,1.223,1.35,None,2.4,2.5,None])
        clock=[100.]
        running=[True]
        fixture=Fixture([])
        fixture.toy.address="fixture"
        real_take=hardware.take
        def take(queue, timeout):
            if queue.maxsize!=1:
                return real_take(queue,timeout)
            stamp=next(times)
            if stamp is None:
                if clock[0]>=102.5:
                    running[0]=False
                raise TimeoutError
            clock[0]=stamp+100
            return clock[0],raw(0,0)
        trace=StringIO()
        with TemporaryDirectory() as tmp,patch.object(hardware,'time') as timer,patch.object(hardware,'take',side_effect=take):
            timer.monotonic.side_effect=lambda:clock[0]
            home=Path(tmp)
            with patch.object(yang_roll,'session',lambda address,link:yang.session(address,home)),patch.object(yang_roll,'load',return_value=dict(checksum='fixture')):
                yang_roll.explore(fixture.toy,trace,connection=fixture.open(),seconds=None,live=lambda:running[0])
            rec=list(map(json.loads,trace.getvalue().splitlines()))
            frames=[r for r in rec if r['event']=='sample']
            self.assertEqual(len(frames),14)
            self.assertAlmostEqual(frames[-1]['brain_t'],1.55)
            self.assertAlmostEqual(frames[-1]['sample']['t'],2.5)
            self.assertEqual(frames[-1]['brain']['writes'],13)
            self.assertTrue(rec[-3]['motor'])
            self.assertEqual(rec[-2]['event'],'stop')
            self.assertEqual(fixture.calls[-2][0],'stop')
