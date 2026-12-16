"""Original Knock Twice commissioning. Default mode reads the audit only."""

import argparse
import hashlib
import json
import math
from pathlib import Path
from queue import Queue
from statistics import mean
import time

from . import hardware as hw
from .power import check_sample, inspect_power, watch_power

HERE = Path(__file__).parent
FROZEN = HERE / "original"
RUNS = HERE / "results" / "knock-t1"
MANIFEST = json.loads((FROZEN / "manifest.json").read_bytes())
DIRECT = {"neutral", "left", "right", "forward", "reverse", "live"}
STAGES = (
    "rate",
    "quiet",
    "incidental",
    "tap",
    "neutral",
    "left",
    "right",
    "forward",
    "reverse",
    "live",
)
ZERO = dict(left=0, right=0)
PROBES = {"left": (15, 0), "right": (0, 15), "forward": (15, 15), "reverse": (-15, -15)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    for path, digest in MANIFEST["files"].items():
        require(
            hashlib.sha256((FROZEN / path).read_bytes()).hexdigest() == digest,
            "Changed original " + path,
        )
    return MANIFEST["commit"]


def signature():
    verify()
    files = [
        Path(__file__),
        HERE / "knock.mjs",
        HERE / "hardware.py",
        HERE / "power.py",
        HERE / "controller-worker.mjs",
        FROZEN / "manifest.json",
    ]
    return hashlib.sha256(b"".join(p.read_bytes() for p in files)).hexdigest()


def translate(raw, origin, mode, polarity=1):
    check_sample(raw)
    a, r = raw["accelerometer"], raw["attitude"]
    gyro = raw["gyroscope"]
    require(
        all(type(gyro[k]) in (int, float) and math.isfinite(gyro[k]) for k in "xyz"),
        "Invalid gyro",
    )
    # Provisional BOLT axes: right/forward/up to forward/left. Validate with marked knocks.
    pitch, roll, yaw = (math.radians(r[k]) for k in ("pitch", "roll", "yaw"))
    x, y, z = (a[k] for k in "xyz")
    right = math.cos(roll) * x - math.sin(roll) * z
    vertical = math.sin(roll) * x + math.cos(roll) * z
    forward = math.cos(pitch) * y + math.sin(pitch) * vertical
    pose = dict(
        pos=[v - o for v, o in zip(hw.planar(raw["locator"]), origin)],
        velocity=hw.planar(raw["velocity"]),
        th=-yaw,
        yawRate=-math.radians(gyro["z"]),
    )
    return dict(mode=mode, acc=[polarity * forward, -polarity * right], pose=pose)


def timing(stamps):
    gaps = [(b - a) * 1000 for a, b in zip(stamps, stamps[1:])]
    return dict(
        samples=len(stamps),
        mean_ms=mean(gaps) if gaps else None,
        max_ms=max(gaps, default=None),
        min_ms=min(gaps, default=None),
        passed=bool(
            gaps
            and len(gaps) >= 250
            and 19 <= mean(gaps) <= 21
            and min(gaps) > 0
            and max(gaps) <= 30.00001
            and stamps[-1] - stamps[0] >= 4.99999
        ),
    )


def evaluate(rows, angle):
    direction = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))

    def along(x):
        return sum(a * b for a, b in zip(x, direction))

    hits = [r for r in rows if r["mind"]["hungry"]["pulse"]]
    result = dict(
        hits=len(hits),
        quiet=not hits,
        correct=False,
        split=False,
        travel_mm=None,
        disconnected=all(not any(r["mind"]["deaf"]["wheels"]) for r in rows),
    )
    if not hits:
        return result
    hit = hits[0]
    k = hit["tick"]
    result.update(onset=k, correct=along(hit["mind"]["hungry"]["direction"]) > 0)
    if k + 5 < len(rows):
        m = rows[k + 5]["mind"]
        result.update(
            split=m["hungry"]["motor"] > 0 > m["fed"]["motor"],
            tired=m["tired"]["motor"],
            hungry=m["hungry"]["motor"],
            fed=m["fed"]["motor"],
        )
    end = hits[-1]["tick"] + 80
    if end < len(rows):
        distance = lambda r: along(r["sample"]["pose"]["pos"])
        result.update(
            travel_mm=1000 * (distance(rows[end]) - distance(hit)),
            released=all(r["applied"] == ZERO for r in rows[end:]),
        )
    return result


def paths():
    return sorted(RUNS.glob("*.jsonl"))


def logs():
    for path in paths():
        start = row = None
        with path.open("rb") as stream:
            for line in stream:
                if not line.endswith(b"\n"):
                    break
                row = json.loads(line)
                if row["event"] == "summary":
                    yield row
                elif row["event"] == "start":
                    start = row
            require(start and row, "Incomplete session header")
            if row["event"] != "summary":
                yield dict(start, passed=False)


def gate(records, stage, angle, mode, pattern):
    """Only contiguous evidence from this adapter, body and polarity is usable."""

    def last(kind, n):
        return [r for r in records if r["stage"] == kind][-n:]

    def passed(kind, n):
        runs = last(kind, n)
        return len(runs) == n and all(r["passed"] for r in runs)

    if stage == "rate":
        return
    require(passed("rate", 3), "Need three consecutive five-second rate passes")
    if stage in ("quiet", "incidental", "tap"):
        return
    require(
        passed("quiet", 1) and passed("incidental", 1),
        "Quiet and incidental controls required",
    )
    taps = []
    for bearing in [0, 90, 180, 270]:
        group = [r for r in records if r["stage"] == "tap" and r["angle"] == bearing][
            -5:
        ]
        require(len(group) == 5, "Need five taps per marked side")
        taps.extend(group)
    require(
        sum(r["passed"] for r in taps) >= 18,
        "Need 18/20 marked taps with opposite choices",
    )
    if stage == "neutral":
        return
    require(passed("neutral", 1), "Need a contained neutral command timing pass")
    for kind in PROBES:
        if stage == kind:
            return
        require(passed(kind, 1), "Verify contained " + kind + " response first")
    if pattern == "single" and mode in ("hungry", "fed"):
        require(angle == 0, "Use the same forward mark for all five pairs")
        trials = primary(records)
        i = len(trials)
        require(i < 10, "Five pairs complete. Review this campaign.")
        require(
            mode == ("hungry", "fed", "fed", "hungry")[i % 4],
            "Alternate pair order, starting hungry",
        )
    else:
        require(
            len(primary(records)) == 10 and pairs(records) >= 4,
            "Complete five pairs with four successes before extended trials",
        )


def primary(records):
    return [
        r
        for r in records
        if r["stage"] == "live"
        and r["pattern"] == "single"
        and r["mode"] in ("fed", "hungry")
    ]


def pairs(records):
    trials = primary(records)
    return sum(a["passed"] and b["passed"] for a, b in zip(trials[::2], trials[1::2]))


def eligible(start, stats, rows):
    if not stats["passed"] or not stats["disconnected"]:
        return False
    stage = start["stage"]
    if stage == "rate":
        return True
    if stage in ("quiet", "incidental", "neutral", *PROBES):
        return stats["quiet"]
    if not stats["correct"] or not 100 <= stats["onset"] <= 149:
        return False
    if stage == "tap":
        return stats["hits"] == 1 and stats["split"]
    n = {"single": 1, "quick": 2, "spaced": 2}[start["pattern"]]
    if stats["hits"] != n or stats["travel_mm"] is None or not stats["released"]:
        return False
    if not any(r["applied"] != ZERO for r in rows) and start["mode"] != "tired":
        return False
    if n == 2:
        ticks = [r["tick"] for r in rows if r["mind"]["hungry"]["pulse"]]
        if (
            abs(ticks[1] - ticks[0] - ({"quick": 36, "spaced": 59}[start["pattern"]]))
            > 1
        ):
            return False
    return True


def allowed_command(start, tick, requested):
    stage = start["stage"]
    if stage in PROBES and 100 <= tick < 105:
        return dict(zip(("left", "right"), PROBES[stage]))
    if stage != "live":
        return ZERO
    peak = max(abs(requested[k]) for k in ZERO)
    pair = hw.motor_pair({k: requested[k] * 30 / max(30, peak) for k in ZERO}, 30)
    # Reject clipping that changes the sign of either drive or turn.
    for sign in (-1, 1):
        before = requested["left"] + sign * requested["right"]
        after = pair["left"] + sign * pair["right"]
        require(
            (before == 0 and after == 0) or before * after > 0,
            "Clipping loses steering or drive",
        )
    return pair


def stream(toy, start, step, write, now=time.monotonic):
    stage = start["stage"]
    active = stage in DIRECT
    alerts, packets = Queue(), Queue()
    power = inspect_power(toy)
    write(dict(event="power", **power))
    require(power["allowed"], "Need OK battery and T1 off charger")
    watch_power(toy, alerts)
    sensors = toy.sensor_control

    def receive(packet):
        packets.put((now(), packet))

    def check():
        require(alerts.empty(), "Power changed")

    rows, stamps = [], []
    origin = None
    last = None
    onsets = []
    sensors.add_sensor_data_listener(receive)
    try:
        if active:
            toy.set_stabilization(0)
            hw.send_pair(toy, ZERO)
        sensors.set_interval(start.get("request_ms", 20))
        sensors.enable(*hw.SENSORS, "gyroscope")
        deadline = now() + 7
        while now() < deadline:
            check()
            timeout = (
                1 if last is None else max(0, last + 0.030 - now()) if active else 0.4
            )
            stamp, raw = hw.take(packets, timeout)
            if origin is None:
                origin = hw.planar(raw["locator"])
            tick = len(rows)
            if last is not None:
                require(stamp > last, "Unordered sensor data")
                if active:
                    require(stamp - last <= 0.030, "Missed sensor deadline")
            last = stamp
            stamps.append(stamp)
            sample = translate(raw, origin, start["mode"], start["polarity"])
            request = step(sample, tick)
            mind = request.pop("mind")
            require(not any(mind["deaf"]["wheels"]), "Perception control moved")
            if stage == "live":
                if mind["hungry"]["pulse"]:
                    onsets.append(tick)
                    require(100 <= onsets[0] <= 149, "Off-cue knock")
                    gap = {"single": 0, "quick": 36, "spaced": 59}[start["pattern"]]
                    if len(onsets) > 1:
                        require(
                            len(onsets) == 2
                            and gap
                            and abs(tick - onsets[0] - gap) <= 1,
                            "Unexpected extra knock",
                        )
                if tick >= 150 and not onsets:
                    raise ValueError("No timely knock")
            pair = allowed_command(start, tick, request)
            sent = None
            if active:
                check()
                require(now() - stamp < 0.020 and packets.empty(), "Stale motor input")
                if stage == "live":
                    require(
                        tick >= 100 or not any(pair.values()),
                        "Unexpected warmup response",
                    )
                    require(math.hypot(*sample["pose"]["pos"]) < 0.25, "Travel limit")
                if tick >= 10:
                    require(
                        0.019 <= ((stamp - stamps[0]) / tick) <= 0.021,
                        "Mean cadence out of bounds",
                    )
                sent = now()
                hw.send_pair(toy, pair)
            elapsed = now() - stamp
            row = dict(
                event="frame",
                tick=tick,
                t=stamp - stamps[0],
                raw=raw,
                sample=sample,
                requested=request,
                applied=pair,
                sent=sent,
                elapsed=elapsed,
                mind=mind,
            )
            rows.append(row)
            write(row)
            if active:
                require(elapsed < 0.020, "Command missed its 20 ms budget")
            if tick == 100 and stage in ("tap", "live", "incidental"):
                print("Cue now", flush=True)
            if row["t"] >= 5 and (tick >= 250 or row["t"] >= 5.25):
                break
            require(tick < 270, "Stream outside timing envelope")
        check()
    finally:
        try:
            if active:
                hw.send_pair(toy, ZERO)
                write(dict(event="stop", applied=ZERO))
        finally:
            sensors.remove_sensor_data_listener(receive)
            sensors.disable(*hw.SENSORS, "gyroscope")
    stats = timing(stamps)
    if rows:
        stats.update(
            evaluate(rows, start["angle"]),
            max_latency_ms=1000 * max(r["elapsed"] for r in rows),
        )
    return stats, rows


def record(toy, start, path):
    with path.open("x", encoding="utf-8") as file:

        def write(row):
            hw.emit(file, row)

        write(start)
        try:
            with (
                hw.worker(str(HERE / "knock.mjs"), "deploy") as step,
                hw.connected(toy) as body,
            ):
                stats, rows = stream(body, start, step, write)
            ok = eligible(start, stats, rows)
            stage = start["stage"]
            print(json.dumps(stats), flush=True)
            if stage in DIRECT:
                stats["stop_confirmed"] = (
                    input("Physically stopped? Type stopped to confirm: ") == "stopped"
                )
                ok = ok and stats["stop_confirmed"]
            if ok and stage in PROBES:
                ok = (
                    input(
                        "Correct motor polarity, heading, odometry and balance? Type verified: "
                    )
                    == "verified"
                )
            if ok and stage == "live":
                mm = float(
                    input(
                        "Measured displacement at 1.6 s in mm (+ toward knock, - away): "
                    )
                )
                require(math.isfinite(mm), "Invalid floor measurement")
                stats["external_mm"] = mm
                if start["pattern"] == "single" and start["mode"] in ("hungry", "fed"):
                    sign = 1 if start["mode"] == "hungry" else -1
                    ok = (
                        sign * mm >= 10
                        and sign * stats["travel_mm"] >= 10
                        and stats["split"]
                    )
        except BaseException as exc:
            write(dict(start, event="summary", passed=False, error=type(exc).__name__))
            raise
        result = dict(start, **stats)
        result.update(event="summary", passed=ok)
        write(result)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage", choices=(*STAGES, "status"), default="status", nargs="?"
    )
    parser.add_argument("--angle", type=int, choices=(0, 90, 180, 270), default=0)
    parser.add_argument(
        "--mode", choices=("hungry", "fed", "tired", "forget"), default="hungry"
    )
    parser.add_argument(
        "--pattern", choices=("single", "quick", "spaced"), default="single"
    )
    parser.add_argument("--polarity", type=int, choices=(-1, 1), default=1)
    parser.add_argument(
        "--request-ms",
        type=int,
        choices=(15, 20),
        default=20,
        help="BLE sensor request only. Original pilot always requires 50 Hz.",
    )
    parser.add_argument("--arm", action="store_true")
    parser.add_argument("--contained", action="store_true")
    args = parser.parse_args()
    version = signature()
    if args.stage == "status":
        records = list(logs())
        print(verify(), len(records), "sessions")
        for r in records:
            print(r["stage"], r["mode"], r["angle"], r["passed"], r.get("error", ""))
        return
    from pandora import workbench, needs
    from .operation import identity

    with needs.database() as db:
        id_ = db.execute("SELECT body FROM body_names WHERE nickname='T1'").fetchone()[
            0
        ]
        seq = next(i for i, body, _, _ in workbench.runs(db) if body == id_)
    _, session, _ = workbench.recording(seq)
    require(
        identity(session) == id_ and session["model"] == "Sphero BOLT", "Wrong body"
    )
    records = [
        r
        for r in logs()
        if r["body"] == id_
        and r["signature"] == version
        and r["polarity"] == args.polarity
        and r.get("request_ms", 20) == args.request_ms
    ]
    gate(records, args.stage, args.angle, args.mode, args.pattern)
    if args.stage in DIRECT:
        require(
            args.arm and args.contained,
            "Need individual approval and physical containment",
        )
    else:
        require(not args.arm, "Passive sessions never arm")
    if args.stage != "live":
        require(
            args.mode == "hungry" and args.pattern == "single",
            "Conditions apply only to live trials",
        )
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT

    robots = [
        t
        for t in scanner.find_toys(toy_types=(BOLT,))
        if t.address.casefold() == session["address"].casefold()
    ]
    require(len(robots) == 1, "T1 unavailable")
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / f"{time.time_ns()}.jsonl"
    start = dict(
        event="start",
        body=id_,
        signature=version,
        seed=1,
        period_ms=20,
        commit=verify(),
        **vars(args),
    )
    result = record(robots[0], start, path)
    print(
        path,
        "pass" if result["passed"] else "hold",
        pairs(records + [result]),
        "successful pairs",
    )


if __name__ == "__main__":
    main()
