"""Supervised physical test of the frozen first-want circuit. CLI only."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from pandora import workbench, needs
from sphero import hardware as hw, operation, light

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "spawn/local/first-want-1"
SETTINGS = "47ed0954f93bb260a5025a4a72bd324800f2eaddfc9ec31dbda1d111998f467b"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def choose(episodes):
    raw = (MODEL / "settings.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SETTINGS, "Changed settings")
    sources = json.loads((MODEL / "request.json").read_bytes())["sources"]
    for path in ("pandora/first_want.mjs", "pandora/light_mind.mjs", "volumes/engine.mjs"):
        require(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sources[path],
                "Changed supplier")
    data = dict(cfg=json.loads(raw), episodes=episodes)
    return json.loads(subprocess.run(
        ["node", "pandora/first_body.mjs"], cwd=ROOT, input=json.dumps(data, allow_nan=False),
        text=True, capture_output=True, check=True, timeout=10).stdout)


class Envelope:
    def __init__(self, action):
        require(action["name"] in ("east", "north") and action["units"] == 30
                and action["seconds"] == 1.2, "Unreviewed action")
        self.units = min(20, action["units"])
        self.start = None
        self.last = 0
        self.still = 0
        self.done = False

    def __call__(self, sample, frame):
        t = sample["t"]
        v = math.hypot(*sample["velocity"])
        d = math.hypot(*sample["position"])
        require(math.isfinite(t+v+d) and 0 <= t-self.last <= .22, "Unstable timing")
        self.last = t
        require(d < .19 and v < .24, "Motion outside test envelope")
        if self.start is None:
            self.still = self.still+1 if v < .01 else 0
            require(t < 1.2, "Not still before roll")
            if self.still >= 4 and t >= .45:
                self.start = t
        if self.start is None:
            return hw.STOP
        # Reserve one sensor interval for the stop request.
        if t-self.start >= .98 or d >= .125:
            self.done = True
        return hw.STOP if self.done else dict(speed=self.units/200, heading=0)


def assess(rows, action):
    report = operation.summarize(rows)
    require(rows[-1]["event"] == "finished" and report["fresh"] and report["power_ok"]
            and not report["failed"] and report["max_gap_ms"] < 220, "Incomplete session")
    samples = [r for r in rows if r["event"] == "sample"]
    require(len(samples) >= 37 and all(math.hypot(*r["sample"]["velocity"]) < .01
            for r in samples[-4:]), "Stop unconfirmed")
    sent = [r for r in rows if r["event"] == "command" and r["sent"]]
    seconds = 0
    if action["name"] != "wait":
        require(report["stop_requested"] and report["powered"] and sent[-1]["motor"] == 0
                and report["peak_mm"] < 190, "Check motion and stop")
        seconds = sent[-1]["send_t"] - sent[0]["send_t"]
        require(0 < seconds <= 1.2, "Check command duration")
    else:
        require(not sent and report["peak_mm"] < 10, "Moved during wait")
    values = [light.reading(r["raw"]) for r in samples[:37]]
    require(None not in values, "Missing light")
    baseline = mean(values[:3])
    return dict(name=action["name"], trace=[x-baseline for x in values],
                light=[round(baseline, 2), round(mean(values[-4:]), 2)],
                peak_mm=report["peak_mm"], seconds=round(seconds, 3),
                speed_mm_s=report["last_speed_mm_s"], volts=report["volts"])


def capture(path, action, session):
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    robots = [t for t in scanner.find_toys(toy_types=(BOLT,))
              if t.address.casefold() == session["address"].casefold()]
    require(len(robots) == 1, "T1 unavailable")
    heading = {"wait": 0, "east": 0, "north": 270}[action["name"]]
    step = None if action["name"] == "wait" else Envelope(action)
    args = SimpleNamespace(mode="controller" if step else "observe",
                           seconds=5, heading_zero=heading, gain=200)
    sensors = (*hw.SENSORS, "ambient_light")
    validate = hw.check_sample

    def check(raw):
        validate(raw)
        require(light.reading(raw) is not None, "Missing light")

    with path.open("x", encoding="utf-8") as stream:
        hw.emit(stream, dict(event="session", format=1, mode=args.mode, name=session["name"],
            model=session["model"], address=session["address"], sensors=sensors,
            period_ms=hw.PERIOD_MS, heading_zero=heading, gain=args.gain,
            controller="pandora/first_want.mjs", choice=action["name"]))
        try:
            with patch.object(hw, "SENSORS", sensors), patch.object(hw, "check_sample", check):
                hw.run_body(hw.connected(robots[0]), args, stream, step)
        except BaseException as exc:
            hw.emit(stream, dict(event="failure", error=type(exc).__name__))
            raise
        hw.emit(stream, dict(event="finished"))


def run(folder, count):
    require(1 <= count <= 7, "Outside session budget")
    folder.mkdir(exist_ok=False)
    _, session, _ = workbench.recording(11)
    with needs.database() as db:
        body = db.execute("SELECT body FROM body_names WHERE nickname='T1'").fetchone()[0]
    require(session["model"] == "Sphero BOLT" and operation.identity(session) == body,
            "Wrong robot")
    episodes = []
    for i in range(count):
        decision = choose(episodes)
        action = decision["action"]
        (folder / f"decision-{i}.json").write_text(json.dumps(decision))
        print(i+1, action["name"], decision["priorities"], "cut", decision["withoutProgress"], flush=True)
        path = folder / f"choice-{i}.jsonl"
        capture(path, action, session)
        report = operation.review(path)
        outcome = assess(list(map(json.loads, path.read_bytes().splitlines())), action)
        outcome["digest"] = report["digest"]
        episodes.append(outcome)
        (folder / f"memory-{i}.json").write_text(json.dumps(episodes))
        print({k:v for k,v in outcome.items() if k not in ("trace","digest")}, flush=True)
        require(sum(x["peak_mm"] for x in episodes) < 950, "Travel budget reached")
    (folder / "next-unexecuted.json").write_text(json.dumps(choose(episodes)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--arm-supervised", required=True, type=int, choices=range(1,8))
    opts = parser.parse_args()
    run(opts.folder, opts.arm_supervised)

