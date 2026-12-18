"""Host-side commissioning and bounded controller runs for BOLT and SPRK+."""

import argparse
from contextlib import contextmanager, nullcontext
import json
import math
from pathlib import Path
from queue import Empty, Full, Queue
import subprocess
import sys
from threading import Lock, Thread
import time
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sphero.power import check_sample, inspect_power, watch_power




PERIOD_MS = 100
SAMPLE_TIMEOUT = 0.4
COMMAND_TIMEOUT = 0.2
MAX_MOTOR = 30
ROLL_REFRESH = 0.4
SENSORS = ("locator", "velocity", "accelerometer", "attitude")
STOP = {"speed": 0.0, "heading": 0.0}


def emit(stream, value):
    print(json.dumps(value, allow_nan=False, separators=(",", ":")), file=stream, flush=True)


def take(queue, timeout):
    try:
        return queue.get(timeout=timeout)
    except Empty as error:
        raise TimeoutError("Timed out waiting for a fresh observation or controller reply") from error


def planar(data):
    # Device right/forward (cm or cm/s) to arena forward/left (m or m/s).
    return [data["y"] / 100, -data["x"] / 100]


def observation(t, raw, origin, previous, command):
    position = [value - start for value, start in zip(planar(raw["locator"]), origin)]
    velocity = planar(raw["velocity"])
    acceleration = [0.0, 0.0]
    if previous is not None:
        dt = t - previous["t"]
        acceleration = [(now - old) / dt for now, old in zip(velocity, previous["velocity"])]
    return dict(t=t, position=position, velocity=velocity, acceleration=acceleration, command=command)


def roll_limit(value):
    cap = value() if callable(value) else value
    if type(cap) is not int or not 0 <= cap <= 255:
        raise ValueError("Expected motor cap in 0..255")
    return cap


def encode(command, gain, heading_zero, last_heading, *, cap=MAX_MOTOR):
    speed, heading = command["speed"], command["heading"]
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in (speed, heading)):
        raise ValueError("Expected finite speed and heading")
    motor = round(min(roll_limit(cap), max(0, speed) * gain))
    angle = round(heading_zero - math.degrees(heading % math.tau)) % 360 if motor else last_heading
    applied = dict(speed=motor / gain, heading=math.radians(heading_zero - angle) % math.tau)
    return motor, angle, applied


@contextmanager
def worker(module, mode="controller", *, cancel=None, env=None):
    script = Path(__file__).with_name("controller-worker.mjs")
    process = subprocess.Popen(
        ["node", str(script), module, mode], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        text=True, encoding="utf-8", env=env,
    )
    replies = Queue()

    def receive():
        for line in process.stdout:
            replies.put(line)
        replies.put(None)

    def reply(timeout):
        if cancel is None:
            line = take(replies, timeout)
        else:
            while not cancel():
                try:
                    line = replies.get(timeout=.1)
                    break
                except Empty:
                    continue
            else:
                raise InterruptedError("Controller stopped")
        if line is None:
            raise RuntimeError("Controller process exited")
        return json.loads(line)

    reader = Thread(target=receive, daemon=True)
    reader.start()
    try:
        if reply(10) != {"ready": True}:
            raise RuntimeError("Controller did not report readiness")

        def step(sample, frame):
            emit(process.stdin, dict(sample=sample, frame=frame))
            return reply(COMMAND_TIMEOUT)

        yield step
    finally:
        if process.poll() is None:
            process.kill()
        process.wait()
        reader.join()
        process.stdin.close()
        process.stdout.close()


@contextmanager
def connected(toy):
    from spherov2.utils import ToyUtil

    with toy:
        toy.wake()
        ToyUtil.set_locator_flags(toy, False)
        ToyUtil.reset_locator(toy)
        yield toy


def listen(body, args, trace):
    """Keep accelerometer bursts separate from the motion controller's one-frame queue."""
    packets = Queue()
    lock = Lock()

    def receive(raw):
        # The SDK dispatches callbacks on separate threads. Timestamp and enqueue
        # together so recorded intervals describe delivery order on the host.
        with lock:
            packets.put_nowait((time.monotonic(), raw))

    with body as toy:
        toy.wake()
        sensors = toy.sensor_control
        sensors.set_interval(args.interval_ms)
        sensors.add_sensor_data_listener(receive)
        frame = 0
        announced = False
        try:
            sensors.enable("accelerometer")
            deadline = time.monotonic() + args.seconds
            while True:
                try:
                    received, raw = packets.get(timeout=max(0, deadline - time.monotonic()))
                except Empty:
                    break
                if received > deadline:
                    break
                if frame == 0:
                    first_sample = received
                    print("Receiving accelerometer samples. Keep still.", file=sys.stderr, flush=True)
                elif not announced and received - first_sample >= 1.5:
                    print("Quiet lead-in complete.", file=sys.stderr, flush=True)
                    announced = True
                xyz = {axis: raw["accelerometer"][axis] for axis in "xyz"}
                emit(trace, dict(event="sample", frame=frame, host_t=received,
                                 raw=dict(accelerometer=xyz)))
                frame += 1
        finally:
            sensors.disable("accelerometer")
            sensors.remove_sensor_data_listener(receive)
        if not frame:
            raise TimeoutError("No accelerometer samples received during listening")


def motor_pair(request, limit):
    result = {}
    for key in ("left", "right"):
        value = request.get(key)
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("Expected finite left and right motor commands")
        result[key] = round(max(-limit, min(limit, value)))
    return result


def send_pair(toy, pair):
    # spherov2 0.12.1 Drive.RawMotorModes on BOLT (off, forward, reverse).
    def channel(value):
        return (0 if not value else 1 if value > 0 else 2, abs(value))
    toy.set_raw_motors(*channel(pair["left"]), *channel(pair["right"]))


class SensorClock:
    """Pause lost time beyond the volume's integration range. Never invent frames."""
    def __init__(self):
        self.last = None
        self.t = 0.

    def advance(self, received):
        if not math.isfinite(received):
            raise ValueError("Invalid reception time")
        if self.last is not None:
            gap = received - self.last
            if gap <= 0:
                return None
            self.t += gap if gap <= .399 else PERIOD_MS / 1000
        self.last = received
        return self.t


def run_body(body, args, trace, step, *, observe_sample=None, report=None, finished=None, continuous=None):
    clock = SensorClock() if continuous else None
    if continuous and args.mode != "controller":
        raise ValueError("Continuous mode requires roll control")
    latest = Lock()
    packets = Queue(maxsize=1)

    def receive(raw):
        if clock:
            with latest:
                try:
                    packets.get_nowait()
                except Empty:
                    pass
                packets.put_nowait((time.monotonic(), raw))
            return
        packet = (time.monotonic(), raw)
        try:
            packets.put_nowait(packet)
        except Full:
            # Keep the older pending sample. The consumer checks its age before rolling.
            pass

    direct = getattr(args, "mode", None) == "deploy"
    neutral = dict(left=0, right=0)
    command = neutral if direct else STOP
    heading = 0 if direct else round(args.heading_zero) % 360
    applied_motor = 0
    last_roll = -math.inf
    previous = None
    last_received = None
    frame = 0
    with body as toy:
        alerts = Queue()
        power = inspect_power(toy)
        emit(trace, dict(event="power", **power))
        if getattr(args,'relink',False) and power.get('error') in ('TimeoutError','BleakError','OSError'):
            raise TimeoutError("Power query lost its link")
        if step is not None:
            if not power["allowed"]:
                raise RuntimeError(f"Motion blocked. Battery {power['state']}, charger {power['charger']}. Check power off the cradle.")
            watch_power(toy, alerts)

        def healthy():
            if not alerts.empty():
                state = alerts.get_nowait()
                emit(trace, dict(event="power", state=state, allowed=False, voltage=None, charger="UNKNOWN"))
                raise RuntimeError("Battery changed to "+state)

        healthy()
        drive = None if direct else toy.drive_control
        try:
            if direct:
                toy.set_stabilization(0)  # StabilizationIndexes.NO_CONTROL_SYSTEM
                send_pair(toy, neutral)
                emit(trace, dict(event="stabilization", enabled=False))
            elif step is not None:
                drive.roll_stop(heading)
            sensors = toy.sensor_control
            sensors.add_sensor_data_listener(receive)
            sensors.set_interval(PERIOD_MS)
            channels=SENSORS+('gyroscope',) if getattr(args,'gyro',False) else SENSORS
            sensors.enable(*channels)
            opened = time.monotonic()
            deadline = opened + args.seconds
            while time.monotonic() < deadline:
                healthy()
                if clock and not continuous():
                    break
                stale_at = (last_received if last_received is not None else opened) + SAMPLE_TIMEOUT
                timeout = min(stale_at, deadline) - time.monotonic()
                try:
                    received, raw = take(packets, .1 if clock else max(0, timeout))
                except TimeoutError:
                    if clock:
                        if getattr(args,'relink',False) and time.monotonic()-stale_at>3:
                            raise TimeoutError("Sensor stream stalled")
                        continue
                    if previous is None or stale_at <= deadline:
                        raise
                    break
                if time.monotonic() - received >= SAMPLE_TIMEOUT:
                    if clock:
                        continue
                    raise TimeoutError("Observation became stale")
                try:
                    check_sample(raw)
                except (ValueError, AttributeError) as error:
                    if not clock:
                        raise
                    emit(trace, dict(event="invalid", reason=str(error)))
                    continue
                if previous is None:
                    start, origin = received, planar(raw["locator"])
                elif received <= last_received:
                    continue
                last_received = received
                sample = observation(received - start, raw, origin, previous, command)
                if clock:
                    # Acceleration above uses physical time. Keep that time in the trace.
                    sensor_t = clock.advance(received)
                    if sensor_t is None:
                        continue
                if direct:
                    sample.update(accelerometer=raw["accelerometer"], attitude=raw["attitude"])
                previous = sample
                row = dict(event="sample", frame=frame, host_t=received, sample=sample, raw=raw)
                if observe_sample is not None:
                    if clock:
                        row["brain_t"] = sensor_t
                    row["brain"] = observe_sample(row)
                emit(trace, row)
                if step is not None and time.monotonic() < deadline:
                    try:
                        requested = step(sample, frame)
                    except InterruptedError:
                        if clock and not continuous():
                            break
                        raise
                    if clock and not continuous():
                        break
                    if direct:
                        applied = motor_pair(requested, args.motor_limit)
                    else:
                        motor, angle, applied = encode(requested, args.gain, args.heading_zero, heading,
                                                       cap=getattr(args, "roll_cap", MAX_MOTOR))
                    now = time.monotonic()
                    if now - received >= SAMPLE_TIMEOUT:
                        if clock:
                            emit(trace, dict(event="late", frame=frame, age=now-received))
                            frame += 1
                            continue
                        raise TimeoutError("Controller command is based on stale telemetry")
                    if now >= deadline:
                        break
                    healthy()
                    if direct:
                        send_pair(toy, applied)
                        returned = time.monotonic()
                        command = applied
                        emit(trace, dict(event="command", frame=frame, requested=requested,
                                         applied=applied, sent=True, send_t=now, return_t=returned,
                                         elapsed=returned-received))
                        frame += 1
                        continue
                    sent = False
                    if motor and ((motor, angle) != (applied_motor, heading) or now - last_roll >= ROLL_REFRESH):
                        drive.roll_start(angle, motor)
                        last_roll = time.monotonic()
                        applied_motor, heading = motor, angle
                        sent = True
                    elif not motor and applied_motor:
                        drive.roll_stop(angle)
                        applied_motor, heading = motor, angle
                        sent = True
                    command = applied
                    returned = time.monotonic()
                    if report:
                        report("yang", sample["t"], math.hypot(*sample["velocity"]),
                               motor, angle, requested["gate"], sample["velocity"])
                    emit(trace, dict(event="command", frame=frame, requested=requested,
                                     applied=applied, sent=sent, motor=motor, heading_degrees=angle,
                                     send_t=now if sent else None, return_t=returned if sent else None,
                                     elapsed=returned - received))
                frame += 1
                if finished and finished():
                    break
        finally:
            if direct:
                send_pair(toy, neutral)
                emit(trace, dict(event="stop", applied=neutral, host_t=time.monotonic()))
            elif step is not None:
                drive.roll_stop(heading)
                emit(trace, dict(event="stop", heading_degrees=heading,
                                 host_t=time.monotonic()))


def bounded(low, high):
    def parse(value):
        number = float(value)
        if not low <= number <= high:
            raise argparse.ArgumentTypeError(f"Expected a number in [{low}, {high}]")
        return number
    return parse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("scan", help="List nearby supported robots without connecting")
    for mode in ("listen", "observe", "pulse", "controller", "deploy"):
        sub = commands.add_parser(mode)
        sub.add_argument("--address", required=True, help="Exact address printed by scan")
        sub.add_argument("--out", required=True, type=Path, help="New JSON Lines recording")
        if mode == "listen":
            sub.add_argument("--seconds", type=bounded(0.5, 120), default=30.0)
            sub.add_argument("--interval-ms", type=int, default=20, choices=range(10, 101),
                             metavar="MS", help="Requested BOLT accelerometer interval (10 to 100 ms)")
            continue
        sub.add_argument("--seconds", type=bounded(0.5, 5), default=2.0)
        if mode != "deploy":
            sub.add_argument("--heading-zero", type=bounded(0, 359), default=0.0,
                             help="Device heading aligned with +x in the locator frame")
        if mode in ("pulse", "controller", "deploy"):
            sub.add_argument("--arm", action="store_true", required=True, help="Enable motor commands")
        if mode == "pulse":
            sub.add_argument("--bearing", type=bounded(-180, 180), default=0.0,
                             help="Pulse direction in arena degrees, positive to the left")
            sub.add_argument("--units", "--pulse-units", type=int, default=20, choices=range(1, MAX_MOTOR + 1),
                             metavar=f"1..{MAX_MOTOR}", help="Motor units of the push (default 20)")
            duration = sub.add_mutually_exclusive_group()
            duration.add_argument("--pulse-ms", type=int, choices=(100, 200, 300))
            duration.add_argument("--pulse-seconds", type=bounded(0.1, 1.5), default=0.3,
                             help="Length of the push; the rest of --seconds records the stop")
        if mode == "deploy":
            sub.add_argument("module", help="BOLT controller returning signed left and right motor units")
            sub.add_argument("--motor-limit", type=int, default=MAX_MOTOR, metavar="1..255")
        if mode == "controller":
            sub.add_argument("module", help="Twin controller source exporting createController()")
            sub.add_argument("--gain", required=True, type=bounded(1, 10000),
                             help="Calibrated motor units per metre/second")
    args = parser.parse_args()
    if getattr(args, "pulse_ms", None) is not None:
        args.pulse_seconds = args.pulse_ms / 1000
    if args.mode == "deploy" and not 1 <= args.motor_limit <= 255:
        parser.error("Expected motor limit in 1..255")

    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    from spherov2.toy.sprk2 import Sprk2

    toys = scanner.find_toys(toy_types=(BOLT, Sprk2))
    if args.mode == "scan":
        for toy in toys:
            print(f"{toy.toy_type.display_name}\t{toy.name}\t{toy.address}")
        if not toys:
            print("No BOLT or SPRK+ discovered.")
        return
    matches = [toy for toy in toys if toy.address.casefold() == args.address.casefold()]
    if len(matches) != 1:
        parser.error("Expected one robot at that address. Run scan to see available robots.")
    toy = matches[0]
    if args.mode == "deploy" and not isinstance(toy, BOLT):
        parser.error("Direct deployment requires BOLT")
    if args.mode == "listen":
        if not isinstance(toy, BOLT):
            parser.error("The listen mode requires a BOLT")
        with args.out.open("x", encoding="utf-8") as trace:
            emit(trace, dict(event="session", format=1, mode="listen", model=toy.toy_type.display_name,
                             sensors=["accelerometer"], period_ms=args.interval_ms, seconds=args.seconds))
            listen(toy, args, trace)
        return
    context = nullcontext(None)
    if args.mode == "pulse":
        args.gain = 200

        def pulse(sample, frame):
            return dict(speed=args.units / args.gain if 0.3 <= sample["t"] < 0.3 + args.pulse_seconds else 0.0,
                        heading=math.radians(args.bearing))

        context = nullcontext(pulse)
    elif args.mode in ("controller", "deploy"):
        context = worker(args.module, args.mode)
    with context as step, args.out.open("x", encoding="utf-8") as trace:
        emit(trace, dict(event="session", format=1, mode=args.mode, name=toy.name,
                         address=toy.address, model=toy.toy_type.display_name, sensors=SENSORS,
                         period_ms=PERIOD_MS, heading_zero=getattr(args, "heading_zero", None),
                         motor_limit=getattr(args, "motor_limit", None),
                         gain=getattr(args, "gain", None), controller=getattr(args, "module", None),
                         bearing=getattr(args, "bearing", None), units=getattr(args, "units", None),
                         pulse_seconds=getattr(args, "pulse_seconds", None)))
        try:
            run_body(connected(toy), args, trace, step)
        except BaseException as exc:
            emit(trace, dict(event="failure", error=type(exc).__name__))
            raise
        else:
            emit(trace, dict(event="finished"))
        finally:
            try:
                from sphero.operation import review
                print(json.dumps(review(args.out), indent=2))
            except Exception as exc:
                print("Body review incomplete. Replay the recording:", exc, file=sys.stderr)


if __name__ == "__main__":
    main()
