"""Two real Chronos workers with synthetic telemetry and no Bluetooth."""
import os
from tempfile import TemporaryDirectory
from threading import Thread
import time
import unittest
from unittest.mock import patch
from sphero.check_hardware import Fixture,raw
from pandora import bolt_console as c


def pair():
    balls={}
    for key in ('yin','yang'):
        f=Fixture([])
        f.name=f.address=key
        sensor=f.toy.sensor_control
        def listen(callback,f=f):
            def feed():
                while 'closed' not in f.calls:
                    callback(dict(raw(0,0),gyroscope=dict(x=0,y=0,z=45)))
                    time.sleep(.1)
            Thread(target=feed,daemon=True).start()
        sensor.add_sensor_data_listener=listen
        balls[key]=[f]
    return balls


class Both(unittest.TestCase):
    def test_restart(self):
        from urllib.request import Request,urlopen
        from urllib.error import HTTPError
        with c.serve(0,chorus=True,supervised=True) as server:
            hub=server.session
            a,b=hub.balls.values()
            a.busy=b.busy=True
            a.status,b.status='Running','Reconnecting'
            thread=Thread(target=server.serve_forever,daemon=True)
            thread.start()
            base='http://'+server.host
            def post(token):
                req=Request(base+'/action',b'restart',{'Origin':base,'X-Chronos':token})
                with urlopen(req,timeout=10) as response:
                    return response.status
            with self.assertRaises(HTTPError) as err:
                post('stale')
            self.assertEqual(err.exception.code,403)
            self.assertFalse(a.stop.is_set() or b.stop.is_set())
            self.assertEqual(post(server.token),202)
            thread.join(5)
            self.assertFalse(thread.is_alive())
            self.assertTrue(a.stop.is_set() and b.stop.is_set())
            with self.assertRaises(ValueError):
                hub.start('scan')

    def test_reconnect_same_device_and_stop(self):
        s=c.Session(chorus=True)
        old=pair()['yin'][0]
        fresh=pair()['yin'][0]
        wrong=pair()['yang'][0]
        s.devices={'one':old}
        s.busy=True
        seen=[]
        def drop(link,args,trace,step,**kwargs):
            with link as toy:
                seen.append(toy)
                if len(seen)==1:
                    raise TimeoutError('lost command')
                if len(seen)==2:
                    error=OSError('Windows canceled connection')
                    error.winerror=-2147023673
                    raise error
                s.start('stop')
        with TemporaryDirectory() as d,patch.dict(os.environ,LOCALAPPDATA=d),patch.object(
                c,'scan',return_value={'yin':[wrong,fresh]}),patch.object(
                c.trial.hardware,'connected',lambda f:f.open()),patch.object(
                c.trial.hardware,'run_body',side_effect=drop),patch.object(
                c.trial,'controller',return_value=old.open()):
            s.work('one')
            self.assertEqual(seen,[old.toy,fresh.toy,fresh.toy])
            self.assertEqual(s.status,'Stopped')
            self.assertIs(s.reconnect(old),old)

    def test_light_packets(self):
        from sphero.compass_light import write,strokes
        from unittest.mock import Mock
        frame=dict(rgb=[255,100,180,4,0,254],line=[0,7,5,2],color=[255,0,7])
        self.assertEqual(list(strokes([6,4,3,3],[1,2,3])),
                         [(45,[*p,1,2,3]) for p in [(6,4),(5,4),(4,3),(3,3)]])
        self.assertEqual(list(strokes([4,4,4,4],[1,2,3])),[(45,[4,4,1,2,3])])
        for panel in (True,False):
            toy=Mock(spec=['_execute']+(['draw_compressed_frame_player_line'] if panel else []))
            with patch('spherov2.commands.io.IO._encode' if panel else
                       'spherov2.commands.sphero.Sphero._encode') as packet:
                result=write(toy,frame)
                self.assertEqual([x.args[1] for x in packet.call_args_list],
                                 [28,47,61] if panel else [32,33])
                self.assertEqual(packet.call_args.args[-1],[0,7,5,2,255,0,7] if panel else [254])
                self.assertEqual(toy._execute.return_value.check_error.call_count,3 if panel else 2)
                self.assertEqual('line' in result,panel)

    def test_select_independently(self):
        hub=c.Twins(gland=True)
        hub.start('yang:brain=chorus')
        s=hub.snapshot()
        self.assertEqual((s['yin']['brain'],s['yang']['brain']),('gland','chorus'))
        self.assertFalse(s['yin']['busy'] or s['yang']['busy'])
        hub.start('yang:brain=original')
        self.assertEqual(hub.snapshot()['yang']['brain'],'original')

    def test_stalled_stream(self):
        s=c.Session()
        s.add({'frame':1})
        with patch.object(c.time,'monotonic',return_value=s.updated+3):
            self.assertEqual(s.snapshot()['status'],'Waiting for telemetry')
        s.add({'frame':2})
        self.assertEqual(s.snapshot()['status'],'Running')

    def test_connection(self):
        events=[]
        class Fake:
            is_connected=True
            def __init__(self,device,**options):
                events.append((device,options['timeout']))
            async def connect(self):
                events.append('connect')
            async def start_notify(self,uuid,callback):
                callback(uuid)
            async def write_gatt_char(self,uuid,data,response):
                events.append((uuid,data,response))
            async def disconnect(self):
                events.append('close')
        with patch('bleak.BleakClient',Fake):
            link=c.Connection('fixture')
            try:
                link.set_callback('read',events.append)
                link.write('motor',b'')
                with self.assertRaises(TimeoutError):
                    link.execute(c.asyncio.sleep(60),timeout=.03)
                async def canceled():
                    raise c.asyncio.CancelledError
                with self.assertRaises(ConnectionError):
                    link.execute(canceled())
            finally:
                link.close()
        self.assertEqual(events,[('fixture',90.),'connect','read',('motor',b'',True),'close'])
        self.assertFalse(link.thread.is_alive())

    def test_pair(self):
        self.check_pair(False)

    def test_gland_pair(self):
        self.check_pair(True)

    def test_chorus_pair(self):
        self.check_pair(True,True)

    def check_pair(self,gland,chorus=False):
        hub=c.Twins(gland,chorus)
        toys=pair()
        def wait(predicate):
            for _ in range(900):
                if predicate():
                    return
                time.sleep(.1)
            self.fail(str([s.status for s in hub.balls.values()]))
        with TemporaryDirectory() as d,patch.dict(os.environ,LOCALAPPDATA=d),patch.object(
                c,'scan',return_value=toys),patch.object(c.trial.hardware,'connected',lambda f:f.open()):
            hub.start('scan')
            wait(lambda:not hub.scanning)
            a,b=hub.balls.values()
            hub.start('yang:level=139')
            ka,kb=next(iter(a.devices)),next(iter(b.devices))
            with self.assertRaises(ValueError):
                hub.start('both:'+kb+':'+ka)
            hub.start('both:'+ka+':'+kb)
            try:
                wait(lambda:all(any(r['motor'] for r in s.rows) for s in (a,b)))
                for s in (a,b):
                    self.assertEqual('impulse' in s.rows[-1],gland)
                    self.assertEqual('chorus' in s.rows[-1],chorus)
                    if chorus:
                        self.assertTrue(s.rows[-1]['chorus']['complete'])
                        self.assertEqual(s.rows[-1]['gyroscope']['z'],45)
                self.assertEqual([max(r['motor'] for r in s.rows) for s in (a,b)],[255,139])
                hub.start('yin:stop')
                wait(lambda:not a.busy)
                last=b.rows[-1]['frame']
                wait(lambda:b.rows[-1]['frame']>last)
            finally:
                hub.start('stop')
                wait(lambda:not a.busy and not b.busy)
            self.assertEqual([a.status,b.status],['Stopped']*2)
            self.assertNotEqual(a.file,b.file)
            for key,level in [('yin',255),('yang',139)]:
                calls=toys[key][0].calls
                self.assertEqual(any('gyroscope' in c for c in calls),chorus)
                self.assertIn(('roll',0,level),calls)
                self.assertEqual(calls[-2][0],'stop')
