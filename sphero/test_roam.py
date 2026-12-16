import unittest, tempfile
from unittest.mock import patch, MagicMock
from . import roam as r
from pandora.roam import rows,SOURCE


class Roam(unittest.TestCase):
    def test_bad_collision(self):
        from .whole_stream import guarded_collision
        from .whole_ports import packet
        decode=MagicMock()
        _,receive=guarded_collision((None,decode))
        events=[]
        receive(events.append,MagicMock(data=b'abc'))
        self.assertEqual(events,[dict(undecoded='616263')])
        decode.assert_not_called()
        receive(events.append,MagicMock(data=bytes(18)))
        decode.assert_called_once()
        raw=rows(SOURCE)[2]['raw']
        with self.assertRaises(RuntimeError):
            packet(0,raw,[0,0],None,{},None,[dict(event='collision_detected',value=events[0])],{})

    def test_gate(self):
        def check(**kw):
            return r.gate(**dict(dict(t=1,v=.05,baseline=7,gap=.1,age=.01),**kw))
        self.assertEqual(check(),'open')
        for t in (4.2,42,3600):
            self.assertEqual(check(t=t),'open')
        self.assertEqual(check(v=.23),'open')
        self.assertEqual(r.encode(dict(speed=1,heading=0),0)[0],20)
        with self.assertRaises(ValueError):check(v=float('nan'))
        for change in [dict(t=.4),dict(baseline=4),dict(gap=.26),dict(age=.3)]:
            with self.assertRaises((TimeoutError,RuntimeError)):check(**change)

    def test_restarts(self):
        folder=r.ROOT/'frankenbolt-roam'
        board=r.load(folder/'board.json')
        parent=r.read_state(folder/'origin.json',board)
        data=rows(SOURCE)
        toy=MagicMock()
        clock=[100.]
        twist=rows(folder/'session-0002/window-02.jsonl')[-1]
        self.assertEqual(twist['event'],'impact notification')
        impact=dict(event='collision_detected',value=dict(acceleration_x=1,acceleration_y=2,
            acceleration_z=3,x_axis=True,y_axis=False,power_x=1,power_y=2,power_z=3,speed=4))
        def frame():
            clock[0]+=.1
            if round(clock[0],1)==102.:return clock[0],twist['raw'],twist['events']
            if round(clock[0],1)==102.1:return clock[0],data[2]['raw'],[impact]
            return clock[0],data[2]['raw'],[]
        with tempfile.TemporaryDirectory() as tmp,r.brain() as call,patch.object(r,'infrared',return_value=None),patch.object(r,'lamps',return_value={}),patch.object(r,'pixel',return_value={}),patch.object(r,'time') as timer:
            timer.monotonic.side_effect=lambda:clock[0]
            call(dict(board=board,saved=r.reconnect(parent['state'])),10)
            r.explore(toy,frame,call,data[1],r.Queue(),r.Path(tmp),board,parent,lambda *args:clock[0]<170)
            trace=rows(r.Path(tmp)/'window-01.jsonl')
            self.assertEqual(trace[20]['events'],twist['events'])
            self.assertNotIn('collision',trace[20]['sample']['ports'])
            self.assertEqual(trace[21]['sample']['ports']['collision'],[1,2,3,1,0,1,2,3,4])
            self.assertEqual(trace[22]['mode'],'open')
            self.assertGreater(trace[-1]['sample']['t'],69)
            self.assertTrue(all(x['mode']=='open' for x in trace[10:-1]))
            path=r.Path(tmp)/'window-01.json'
            child=r.read_state(path,board)
            self.assertEqual(child['parent'],parent['checksum'])
            from pandora.roam import worker
            replay=worker([dict(board=board,saved=r.reconnect(parent['state']),
                                samples=[x['sample'] for x in trace[1:]])])[0]
            self.assertEqual(child['state'],replay['state'])
            self.assertEqual([x['intent'] for x in trace[1:]],replay['rows'])
            self.assertTrue(toy.drive_control.roll_start.called)
            self.assertEqual(toy.drive_control.method_calls[-1][0],'roll_stop')
            path.write_text(path.read_text().replace('SB-978B','other'))
            with self.assertRaises(ValueError):r.read_state(path,board)

