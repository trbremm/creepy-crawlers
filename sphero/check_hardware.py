"""Verify the host port on replay and on an isolated body stand-in."""

from contextlib import contextmanager, nullcontext
from io import StringIO
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sphero import hardware


ROOT = Path(__file__).resolve().parents[1]


class Fixture:
    def __init__(self, packets):
        self.packets = iter(packets)
        self.calls = []
        self.toy = SimpleNamespace(
            get_battery_voltage_state=lambda: SimpleNamespace(name="OK"),
            get_battery_voltage=lambda: 3.9,
            get_charger_state=lambda: 1,
            wake=lambda: self.calls.append("wake"),
            drive_control=SimpleNamespace(
                roll_start=lambda angle, motor: self.calls.append(("roll", angle, motor)),
                roll_stop=lambda angle: self.calls.append(("stop", angle)),
            ),
            sensor_control=SimpleNamespace(
                add_sensor_data_listener=lambda _: None, set_interval=lambda _: None,
                enable=lambda *names: self.calls.append(names),
            ),
        )

    @contextmanager
    def open(self):
        self.toy.wake()
        try:
            yield self.toy
        finally:
            self.calls.append("closed")

    def run(self, step, trace, mode="controller"):
        args = SimpleNamespace(seconds=2, heading_zero=0, gain=200, mode=mode, motor_limit=30)
        with patch.object(hardware.time, "monotonic", return_value=100.1), patch.object(
            hardware, "take", side_effect=self.packet
        ):
            hardware.run_body(self.open(), args, trace, step)

    def packet(self, queue, timeout):
        try:
            return next(self.packets)
        except StopIteration:
            raise TimeoutError("fixture stream ended") from None


def raw(x, y):
    return dict(locator=dict(x=x, y=y), velocity=dict(x=x, y=y),
                accelerometer=dict(x=0, y=0, z=1), attitude=dict(yaw=0,pitch=0,roll=0))


class HardwareChecks(unittest.TestCase):
    def test_listen_keeps_accelerometer_bursts_without_motor_or_locator(self):
        fixture = Fixture([])
        del fixture.toy.drive_control
        sensors = fixture.toy.sensor_control
        packets = [dict(accelerometer=dict(x=i/10, y=-0.2, z=1.1)) for i in range(3)]
        listeners = []
        sensors.add_sensor_data_listener = listeners.append
        sensors.remove_sensor_data_listener = listeners.remove
        sensors.set_interval = lambda ms: fixture.calls.append(ms)
        sensors.disable = lambda name: fixture.calls.append(("disable", name))

        def enable(*names):
            fixture.calls.append(names)
            for packet in packets:
                listeners[0](packet)

        sensors.enable = enable
        args = SimpleNamespace(seconds=30, interval_ms=20)
        trace = StringIO()
        times = [100, 100.013, 100.046]
        # All three callbacks run before the consumer reads the first packet.
        with patch.object(hardware.time, "monotonic", side_effect=times + [100.05] + [131]*4):
            hardware.listen(nullcontext(fixture.toy), args, trace)
        self.assertEqual(listeners, [])
        self.assertEqual(fixture.calls, ["wake", 20, ("accelerometer",), ("disable", "accelerometer")])
        self.assertEqual([json.loads(line) for line in trace.getvalue().splitlines()], [
            dict(event="sample", frame=i, host_t=t, raw=packets[i]) for i, t in enumerate(times)
        ])

    def test_listen_reports_silent_stream(self):
        fixture = Fixture([])
        sensors = fixture.toy.sensor_control
        sensors.disable = lambda name: fixture.calls.append(("disable", name))
        sensors.remove_sensor_data_listener = lambda callback: None
        args = SimpleNamespace(seconds=30, interval_ms=100)
        with patch.object(hardware.time, "monotonic", side_effect=[100, 131]), self.assertRaises(TimeoutError):
            hardware.listen(nullcontext(fixture.toy), args, StringIO())
        self.assertEqual(fixture.calls, ["wake", ("accelerometer",), ("disable", "accelerometer")])

    def test_deploy(self):
        for failure in ("stream", "invalid", "disable"):
            with self.subTest(failure=failure):
                f = Fixture([(100, raw(0, 0)), (100.1, raw(1, 2))])
                del f.toy.drive_control
                def disable(value):
                    f.calls.append(("stabilization", value))
                    if failure == "disable":
                        raise RuntimeError("failed to disable")
                f.toy.set_stabilization = disable
                f.toy.set_raw_motors = lambda *args: f.calls.append(args)
                def step(sample, frame):
                    self.assertEqual(sample["attitude"]["yaw"], 0)
                    self.assertEqual(sample["accelerometer"]["z"], 1)
                    if frame:
                        self.assertEqual(sample["command"], dict(left=-30, right=12))
                        if failure == "invalid":
                            return hardware.STOP
                    return dict(left=-40, right=12)
                error = dict(stream=TimeoutError, invalid=ValueError, disable=RuntimeError)[failure]
                with self.assertRaises(error):
                    f.run(step, StringIO(), "deploy")
                off = (0, 0, 0, 0)
                expected = ["wake", ("stabilization", 0)]
                if failure != "disable":
                    expected += [off, hardware.SENSORS, (2, 30, 1, 12)]
                    if failure == "stream":
                        expected.append((2, 30, 1, 12))
                self.assertEqual(f.calls, expected + [off, "closed"])

    def test_deploy_worker(self):
        with TemporaryDirectory() as directory:
            module = Path(directory) / "raw.mjs"
            module.write_text("export const createController=()=>s=>({left:s.x,right:-s.x});")
            with hardware.worker(str(module), "deploy") as step:
                self.assertEqual(step({"x": 13}, 0), {"left": 13, "right": -13})

    def test_motion_frame_and_heading(self):
        first = hardware.observation(0, raw(10, 20), [0.2, -0.1], None, hardware.STOP)
        second = hardware.observation(0.5, raw(20, 40), [0.2, -0.1], first, hardware.STOP)
        self.assertEqual(second["position"], [0.2, -0.1])
        self.assertEqual(second["acceleration"], [0.4, -0.2])
        for heading, angle in [(0, 0), (math.pi / 2, 270), (-math.pi / 2, 90), (math.pi, 180)]:
            motor, device, _ = hardware.encode(dict(speed=9, heading=heading), 200, 0, 0)
            self.assertEqual((motor, device), (30, angle))
        self.assertEqual(hardware.encode(dict(speed=0, heading=3), 200, 0, 90)[:2], (0, 90))

    def test_observe_keeps_motors_idle(self):
        fixture = Fixture([(100, raw(0, 0)), (100.1, raw(1, 2))])
        trace = StringIO()
        with self.assertRaisesRegex(TimeoutError, "stream ended"):
            fixture.run(None, trace)
        self.assertEqual(fixture.calls, ["wake", hardware.SENSORS, "closed"])
        samples = [e["sample"] for e in map(json.loads,trace.getvalue().splitlines()) if e["event"]=="sample"]
        self.assertEqual(samples[-1]["position"], [0.02, -0.01])

    def test_stop_after_stream_loss(self):
        fixture = Fixture([(100, raw(0, 0))])
        with self.assertRaisesRegex(TimeoutError, "stream ended"):
            fixture.run(lambda *_: dict(speed=0.1, heading=0), StringIO())
        self.assertEqual(fixture.calls[-3:], [("roll", 0, 20), ("stop", 0), "closed"])

    def test_stop_after_invalid_output(self):
        fixture = Fixture([(100, raw(0, 0)), (100.1, raw(0, 0))])
        with self.assertRaisesRegex(ValueError, "finite"):
            fixture.run(lambda _, frame: dict(speed=0.1 if frame == 0 else math.nan, heading=0), StringIO())
        self.assertEqual(fixture.calls[-3:], [("roll", 0, 20), ("stop", 0), "closed"])

    def test_neutral_command_uses_the_device_stop(self):
        fixture = Fixture([(100, raw(0, 0)), (100.1, raw(0, 0))])
        with self.assertRaises(TimeoutError):
            fixture.run(lambda _, frame: dict(speed=0.1 if frame == 0 else 0, heading=0), StringIO())
        self.assertEqual(fixture.calls[-4:], [("roll", 0, 20), ("stop", 0), ("stop", 0), "closed"])

    def test_bump_controller_matches_twin_after_worker_restart(self):
        # Generate the same observation and command pairs used by the browser twin.
        source = """
          import {makeBumpTrial, record} from './docs/sphero/twin.mjs';
          import {createController} from './sphero/brake-on-bump.mjs';
          const control = createController(), inputs = [];
          record(makeBumpTrial({mode:'approaching'}), (sample, frame) => {
            const command = control(sample, frame);
            inputs.push({sample, frame, command});
            return command;
          }, 4);
          console.log(JSON.stringify(inputs));
        """
        tape = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", source], cwd=ROOT, text=True,
        ))
        self.assertEqual({row["command"]["speed"] for row in tape}, {0, 0.62})
        for _ in range(2):
            with hardware.worker(str(ROOT / "sphero/brake-on-bump.mjs")) as step:
                for row in tape:
                    self.assertEqual(step(row["sample"], row["frame"]), row["command"])

    def test_worker_deadline(self):
        with TemporaryDirectory() as directory:
            module = Path(directory) / "slow.mjs"
            module.write_text("export const createController = () => () => new Promise(() => {});")
            with hardware.worker(str(module)) as step, self.assertRaises(TimeoutError):
                step({}, 0)


if __name__ == "__main__":
    unittest.main()
