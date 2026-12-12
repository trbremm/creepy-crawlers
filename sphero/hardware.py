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


def encode(command, gain, heading_zero, last_heading):
    speed, heading = command["speed"], command["heading"]
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in (speed, heading)):
        raise ValueError("Expected finite speed and heading")
    motor = round(min(MAX_MOTOR, max(0, speed) * gain))
    angle = round(heading_zero - math.degrees(heading % math.tau)) % 360 if motor else last_heading
    applied = dict(speed=motor / gain, heading=math.radians(heading_zero - angle) % math.tau)
    return motor, angle, applied


@contextmanager
def worker(module):
    script = Path(__file__).with_name("controller-worker.mjs")
    process = subprocess.Popen(
        ["node", str(script), module], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        text=True, encoding="utf-8",
    )
    replies = Queue()

    def receive():
        for line in process.stdout:
            replies.put(line)
        replies.put(None)

    def reply(timeout):
        line = take(replies, timeout)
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


def run_body(body, args, trace, step):
    packets = Queue(maxsize=1)

    def receive(raw):
        packet = (time.monotonic(), raw)
        try:
            packets.put_nowait(packet)
        except Full:
            # Keep the older pending sample. The consumer checks its age before rolling.
            pass

    command = STOP
    heading = round(args.heading_zero) % 360
    applied_motor = 0
    last_roll = -math.inf
    previous = None
    last_received = None
    frame = 0
    with body as toy:
        drive = toy.drive_control
        try:
            if step is not None:
                drive.roll_stop(heading)
            sensors = toy.sensor_control
            sensors.add_sensor_data_listener(receive)
            sensors.set_interval(PERIOD_MS)
            sensors.enable(*SENSORS)
            opened = time.monotonic()
            deadline = opened + args.seconds
            while time.monotonic() < deadline:
                stale_at = (last_received if last_received is not None else opened) + SAMPLE_TIMEOUT
                timeout = min(stale_at, deadline) - time.monotonic()
                try:
                    received, raw = take(packets, max(0, timeout))
                except TimeoutError:
                    if previous is None or stale_at <= deadline:
                        raise
                    break
                if time.monotonic() - received >= SAMPLE_TIMEOUT:
                    raise TimeoutError("Observation became stale")
                if previous is None:
                    start, origin = received, planar(raw["locator"])
                elif received <= last_received:
                    continue
                last_received = received
                sample = observation(received - start, raw, origin, previous, command)
                previous = sample
                emit(trace, dict(event="sample", frame=frame, host_t=received, sample=sample, raw=raw))
                if step is not None and time.monotonic() < deadline:
                    requested = step(sample, frame)
                    motor, angle, applied = encode(requested, args.gain, args.heading_zero, heading)
                    now = time.monotonic()
                    if now - received >= SAMPLE_TIMEOUT:
                        raise TimeoutError("Controller command is based on stale telemetry")
                    if now >= deadline:
                        break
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
                    emit(trace, dict(event="command", frame=frame, requested=requested,
                                     applied=applied, sent=sent, motor=motor, heading_degrees=angle,
                                     elapsed=time.monotonic() - received))
                frame += 1
        finally:
            if step is not None:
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
    for mode in ("observe", "pulse", "controller", "listen"):
        sub = commands.add_parser(mode)
        sub.add_argument("--address", required=True, help="Exact address printed by scan")
        sub.add_argument("--out", required=True, type=Path, help="New JSON Lines recording")
        if mode == "listen":
            sub.add_argument("--seconds", type=bounded(0.5, 120), default=30.0)
            sub.add_argument("--interval-ms", type=int, default=20, choices=range(10, 101),
                             metavar="MS", help="Requested BOLT accelerometer interval (10 to 100 ms)")
            continue
        sub.add_argument("--seconds", type=bounded(0.5, 5), default=2.0)
        sub.add_argument("--heading-zero", type=bounded(0, 359), default=0.0,
                         help="Device heading aligned with +x in the locator frame")
        if mode in ("pulse", "controller"):
            sub.add_argument("--arm", action="store_true", required=True, help="Enable motor commands")
        if mode == "pulse":
            sub.add_argument("--bearing", type=bounded(-180, 180), default=0.0,
                             help="Pulse direction in arena degrees, positive to the left")
        if mode == "controller":
            sub.add_argument("module", help="Twin controller source exporting createController()")
            sub.add_argument("--gain", required=True, type=bounded(1, 10000),
                             help="Calibrated motor units per metre/second")
    args = parser.parse_args()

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
            return dict(speed=0.1 if 0.3 <= sample["t"] < 0.6 else 0.0,
                        heading=math.radians(args.bearing))

        context = nullcontext(pulse)
    elif args.mode == "controller":
        context = worker(args.module)
    with context as step, args.out.open("x", encoding="utf-8") as trace:
        emit(trace, dict(event="session", format=1, mode=args.mode, name=toy.name,
                         address=toy.address, model=toy.toy_type.display_name, sensors=SENSORS,
                         period_ms=PERIOD_MS, heading_zero=args.heading_zero,
                         gain=getattr(args, "gain", None), controller=getattr(args, "module", None),
                         bearing=getattr(args, "bearing", None)))
        run_body(connected(toy), args, trace, step)


if __name__ == "__main__":
    main()
