"""Exercise both model paths without scanning, Bluetooth or motors."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from importlib.util import find_spec
from queue import Queue
from unittest.mock import Mock
from unittest.mock import patch
from sphero import light_compass as lc


class Body:
    def __init__(self):
        self.sensor_control = self
        self.commands = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.commands.append("closed")

    def wake(self):
        self.commands.append("wake")

    def set_interval(self, period):
        self.commands.append(period)

    def add_sensor_data_listener(self, callback):
        self.listener = callback

    def remove_sensor_data_listener(self, callback):
        assert self.listener is callback
        self.listener = None

    def enable(self, *channels):
        self.commands.append(channels)
        for i in range(4):
            data = {"attitude":{"yaw":[179,-179,-178,-177][i]}}
            if "ambient_light" in channels:
                data["ambient_light"]={"ambient_light":[200,30,198,200][i]}
            self.listener(data)

    def disable(self, *channels):
        self.commands.append("disabled")

    def add_magnetometer_north_yaw_notify_listener(self, callback):
        self.reply = callback

    def remove_magnetometer_north_yaw_notify_listener(self, callback):
        assert self.reply is callback
        self.reply = None

    def magnetometer_calibrate_to_north(self):
        self.commands.append("spin")
        self.reply(354)


class Sensors(unittest.TestCase):
    def setUp(self):
        self.toy = Body()
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/"test.jsonl"

    def replay(self,bolt=True,spin=False):
        with self.path.open("x") as stream, redirect_stdout(StringIO()), patch.object(
                lc.time,"monotonic",side_effect=([9] if spin else [])+[10,10.1,10.2,10.3]):
            lc.record(self.toy,stream,bolt=bolt,spin=spin,seconds=.3)
        self.assertIsNone(self.toy.listener)
        self.assertEqual(self.toy.commands[-2:],["disabled","closed"])
        return lc.report(self.path)

    def test_passive(self):
        r=self.replay()
        self.assertEqual(r["lux_medians"],[200,30,198])
        self.assertEqual(r["relative_turn_deg"],3)
        self.assertIsNone(r["north_yaw_raw"])
        self.assertNotIn("spin",self.toy.commands)

    @unittest.skipUnless(find_spec("spherov2"),"requires pinned hardware SDK")
    def test_pinned_sdk_packet_layout(self):
        from spherov2.controls import v1, v2
        from spherov2.toy.bolt import BOLT
        from spherov2.toy.sprk2 import Sprk2
        for cls, api, bolt in [(BOLT,v2,True),(Sprk2,v1,False)]:
            with self.subTest(model=cls.__name__):
                toy = Mock(sensors=cls.sensors, extended_sensors=cls.extended_sensors)
                toy.name = cls.toy_type.display_name
                control = api.SensorControl(toy)
                q = Queue()
                control.add_sensor_data_listener(q.put)
                control.set_interval(100)
                channels = ["attitude"] + (["ambient_light"] if bolt else [])
                control.enable(*channels)
                deliver = toy.add_sensor_streaming_data_notify_listener.call_args.args[0]
                deliver([1,2,-179,306] if bolt else [1,2,-179])
                expected = {"yaw_deg":-179}
                if bolt:
                    expected["lux"]=306
                self.assertEqual(lc.sample(q.get(timeout=1),bolt),expected)
                control.disable(*channels)

    def test_sprk(self):
        r=self.replay(False)
        self.assertNotIn("lux_medians",r)
        self.assertNotIn("north_yaw_raw",r)
        self.assertIn(("attitude",),self.toy.commands)

    def test_compass(self):
        r=self.replay(spin=True)
        self.assertEqual(r["north_yaw_raw"],354)
        self.assertIsNone(self.toy.reply)

    def test_missing_north(self):
        self.toy.magnetometer_calibrate_to_north=lambda: None
        with self.assertRaises(TimeoutError), redirect_stdout(StringIO()):
            lc.north(self.toy,StringIO(),timeout=0)
        self.assertIsNone(self.toy.reply)

    def test_reject_sprk_spin(self):
        with self.assertRaises(ValueError):
            self.replay(False,True)
        self.assertEqual(self.toy.commands,[])

    def test_no_implicit_spin(self):
        with patch("sys.argv",["rec","north","--address","fake","--out",str(self.path)]), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            lc.main()
        self.assertFalse(self.path.exists())

    def test_bad_recording(self):
        with self.path.open("w") as stream:
            lc.demo(stream)
        r=lc.report(self.path)
        self.assertAlmostEqual(r["largest_yaw_step_deg"],.05)
        lines=self.path.read_text().splitlines()
        self.path.write_text("\n".join(lines[:-1]))
        with self.assertRaises(ValueError):
            lc.report(self.path)

    def test_bad_channels(self):
        for v in (float("nan"),-1,None):
            with self.assertRaises(ValueError):
                lc.sample({"attitude":{"yaw":0},"ambient_light":{"ambient_light":v}},True)
        with self.assertRaises(KeyError):
            lc.sample({"attitude":{"yaw":0}},True)

    def test_failure_cleanup(self):
        self.toy.enable=lambda *channels:self.toy.listener({})
        with self.assertRaises(KeyError):
            self.replay()
        self.assertIsNone(self.toy.listener)
        self.assertEqual(self.toy.commands[-2:],["disabled","closed"])
