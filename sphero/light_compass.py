"""Record ambient light and yaw. Only the explicit north --arm-spin command calibrates."""
import argparse
import json
import math
import os
from pathlib import Path
from queue import Empty, Queue
import statistics
import subprocess
import sys
import threading
import time


def emit(stream, **fields):
    print(json.dumps(fields, allow_nan=False), file=stream, flush=True)


def finite(v):
    if type(v) not in (int, float) or not math.isfinite(v):
        raise ValueError("Invalid sensor value")
    return v


def sample(raw, bolt):
    yaw = finite(raw["attitude"]["yaw"])
    if not -180 <= yaw <= 180:
        raise ValueError("Yaw outside signed degree range")
    row = {"yaw_deg": yaw}
    if bolt:
        lux = finite(raw["ambient_light"]["ambient_light"])
        if lux < 0:
            raise ValueError("Negative ambient light")
        row["lux"] = lux
    return row


def north(toy, stream, timeout=20):
    replies = Queue()
    callback = replies.put
    toy.add_magnetometer_north_yaw_notify_listener(callback)
    try:
        print("Compass calibration starting. BOLT will spin.", flush=True)
        toy.magnetometer_calibrate_to_north()
        try:
            raw = finite(replies.get(timeout=timeout))
        except Empty as error:
            raise TimeoutError("No north notification. North is unknown.") from error
        emit(stream, event="north", host_t=time.monotonic(), north_yaw_raw=raw)
        print("SDK north yaw reference (raw):", raw, flush=True)
    finally:
        toy.remove_magnetometer_north_yaw_notify_listener(callback)


def record(toy, stream, *, bolt, seconds, spin=False):
    if spin and not bolt:
        raise ValueError("Compass calibration requires BOLT")
    channels = ["attitude"] + (["ambient_light"] if bolt else [])
    emit(stream, event="session", format="light-yaw-v1", model="BOLT" if bolt else "SPRK+",
         source="hardware", sensors=channels, period_ms=100, seconds=seconds, spin=spin)
    packets = Queue()
    lock = threading.Lock()

    def receive(raw):
        with lock:
            packets.put((time.monotonic(), raw))

    with toy:
        toy.wake()
        if spin:
            north(toy, stream)
        sensors = toy.sensor_control
        sensors.set_interval(100)
        sensors.add_sensor_data_listener(receive)
        first = None
        stage = -1
        try:
            sensors.enable(*channels)
            while True:
                try:
                    stamp, raw = packets.get(timeout=3 if first is None else 1)
                except Empty as error:
                    raise TimeoutError("Sensor stream missing or stalled") from error
                if first is None:
                    first = stamp
                t = round(stamp-first, 9)
                if t >= seconds:
                    break
                reading = sample(raw, bolt)
                emit(stream, event="sample", host_t=stamp, t=t, **reading)
                part = min(2, int(3*t/seconds+1e-9))
                if part != stage:
                    stage = part
                    print(["Steady light", "Shade the sensor", "Restore the light"][part]
                          if bolt else f"Yaw recording, third {part+1}", flush=True)
        finally:
            try:
                sensors.disable(*channels)
            finally:
                sensors.remove_sensor_data_listener(receive)
    emit(stream, event="end", elapsed=t)


def report(path):
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if not rows or rows[0].get("format") != "light-yaw-v1":
        raise ValueError("Expected a light-yaw-v1 session")
    meta = rows[0]
    points = [r for r in rows if r["event"] == "sample"]
    if len(points)<2 or rows[-1]["event"]!="end":
        raise ValueError("Incomplete recording")
    times = [finite(p["t"]) for p in points]
    gaps = [b-a for a,b in zip(times,times[1:])]
    if min(gaps)<=0 or min(times)<0 or max(times)>=finite(meta["seconds"]):
        raise ValueError("Invalid sample times")
    yaw = [finite(p["yaw_deg"]) for p in points]
    steps = [(b-a+180)%360-180 for a,b in zip(yaw,yaw[1:])]
    result = dict(model=meta["model"], source=meta["source"], samples=len(times),
                  host_hz=round(len(gaps)/sum(gaps),2), max_gap_ms=round(max(gaps)*1000,1),
                  relative_turn_deg=round(sum(steps),2), largest_yaw_step_deg=round(max(map(abs,steps)),2))
    if meta["model"]=="BOLT":
        levels = [[],[],[]]
        for p in points:
            value = finite(p["lux"])
            if value < 0:
                raise ValueError("Negative ambient light")
            levels[min(2,int(3*p["t"]/meta["seconds"]+1e-9))].append(value)
        result["lux_medians"] = [round(statistics.median(v),2) if v else None for v in levels]
        result["north_yaw_raw"] = next((finite(r["north_yaw_raw"]) for r in rows if r["event"]=="north"),None)
    return result


def demo(stream):
    emit(stream,event="session",format="light-yaw-v1",model="BOLT",source="synthetic",
         seconds=12,period_ms=100,spin=False,sensors=["attitude","ambient_light"])
    for k in range(120):
        emit(stream,event="sample",t=k/10,yaw_deg=(359+k*.05)%360-180,
             lux=[300,48,295][k//40]+3*math.sin(k))
    emit(stream,event="end",elapsed=12)


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    sub = parser.add_subparsers(dest="action",required=True)
    sub.add_parser("report").add_argument("path",type=Path)
    for name in ("demo","record","north"):
        p = sub.add_parser(name,allow_abbrev=False)
        p.add_argument("--out",type=Path,required=True)
        if name!="demo":
            p.add_argument("--address",required=True)
            p.add_argument("--seconds",type=int,choices=range(6,61),metavar="6..60",default=15)
        if name=="north":
            p.add_argument("--arm-spin",action="store_true",required=True,help="BOLT spins in place")
    args = parser.parse_args()
    if args.action=="demo":
        with args.out.open("x",encoding="utf8") as stream:
            demo(stream)
    elif args.action!="report":
        if args.out.exists():
            parser.error("Choose a new recording filename")
        if sys.prefix==sys.base_prefix and "LOCALAPPDATA" in os.environ:
            installed = Path(os.environ["LOCALAPPDATA"])/"CreepyCrawlers/bolt-venv/Scripts/python.exe"
            if installed.is_file():
                return subprocess.call([installed,"-B",__file__,*sys.argv[1:]])
        from spherov2 import scanner
        from spherov2.toy.bolt import BOLT
        from spherov2.toy.sprk2 import Sprk2
        toys = scanner.find_toys(toy_types=(BOLT,Sprk2))
        matches = [t for t in toys if t.address.casefold()==args.address.strip().casefold()]
        if len(matches)!=1:
            parser.error("Expected one robot at the scanned address")
        toy = matches[0]
        bolt = isinstance(toy,BOLT)
        if args.action=="north" and not bolt:
            parser.error("SPRK+ supports relative yaw only")
        with args.out.open("x",encoding="utf8") as stream:
            record(toy,stream,bolt=bolt,seconds=args.seconds,spin=args.action=="north" and args.arm_spin)
    print(json.dumps(report(args.path if args.action=="report" else args.out),indent=2))


if __name__=="__main__":
    sys.exit(main())
