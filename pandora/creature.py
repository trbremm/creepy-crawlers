"""A required chain for live creature experiments. Keep the physics adapter narrow."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {"biped/toddler_genome.py": "biped.toddler_genome"}
REFERENCES = {"biped/toddler_walk.py", "biped/toddler_nursery.py", "biped/toddler_hive.py"}
SOURCES = ("pandora/hive.py", "pandora/creature.py", "agent_shelf/dish/words.py",
           "pandora/colony.cjs", "volumes/genome_colonies.cjs",
           "volumes/results/genome_colonies.json", "volumes/field_board.py",
           "volumes/engine.py", "volumes/portable.py", "volumes/boards/relay.json",
           "volumes/boards/relay.weights.json", "library/parts/relay_avg_s3.json",
           "library/parts/relay_avg_s3.pt")
SEEDS = (11, 29, 47)
ARMS = ("live", "swap", "cross_cut", "volume_cut")
TICKS = 50


def target(goal):
    if re.search(r"\b(toddlers?|humanoids?|bipeds?)\b", goal, re.I):
        return "biped/toddler_genome.py"
    raise ValueError("No verified body adapter for that goal. Supply the missing body interface.")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def sources(project):
    def fingerprint(path):
        data = (ROOT/path).read_bytes()
        if not path.endswith(".pt"):
            data = data.replace(b"\r\n", b"\n")
        return hashlib.sha256(data).hexdigest()
    return {path: fingerprint(path)
            for path in SOURCES + project.SOURCES}


@contextmanager
def colony(seed):
    with subprocess.Popen(["node", str(ROOT/"pandora/colony.cjs"), str(seed)], cwd=ROOT,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
        try:
            def receive():
                raw = proc.stdout.readline()
                if not raw:
                    raise ValueError("Colony supplier stopped")
                return json.loads(raw)
            def signal(senses, channel, cross):
                row = dict(senses=senses, channel=channel, cross=cross)
                print(json.dumps(row, allow_nan=False), file=proc.stdin, flush=True)
                return receive()
            yield receive(), signal
        finally:
            proc.stdin.close()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        if proc.returncode:
            raise ValueError("Colony process failed")


def trial(body, board, signal, channel, arm):
    import numpy as np
    from volumes.portable import FieldRunner
    wires = [FieldRunner(board) for _ in range(body.width)]
    rows = []
    for _ in range(TICKS):
        inputs = body.sense()
        values = signal(inputs, channel, arm == "cross_cut")
        field = [wire.step({"signal": value})["first"]
                 for wire, value in zip(wires, values, strict=True)]
        drive = [0.]*body.width if arm == "volume_cut" else field.copy()
        expected = body.scale*np.clip(field, -1, 1)
        if arm == "volume_cut":
            expected.fill(0.)
        motor, pose = body.advance(drive)
        if not np.allclose(motor, expected, rtol=0, atol=1e-10):
            raise ValueError("Body did not consume the field output")
        rows.append(dict(inputs=inputs, colony=values, field=field, motor=motor, pose=pose))
    return rows


def check(rows, info):
    import numpy as np
    if not (info["stages"][0] == 1 and info["stages"][-1] == 32 and
            info["copies"] > 0 and info["links"] > 0 and info["groups"] > 1):
        raise ValueError("No verified colony development")
    if set(rows) != set(ARMS) or any(len(r) != TICKS for r in rows.values()):
        raise ValueError("Incomplete intervention matrix")
    def series(arm, name):
        return np.array([tick[name] for tick in rows[arm]])
    result = {}
    for arm in ARMS[1:]:
        def delta(name):
            return abs(series("live", name)-series(arm, name)).max(axis=1)
        if delta("inputs")[0].max() != 0:
            raise ValueError("Unequal starts")
        if arm == "volume_cut":
            if np.any(series(arm, "motor")):
                raise ValueError("Motor bypass with volume disconnected")
        elif delta("colony").max() < 1e-7:
            raise ValueError("Disconnected colony or plan: "+arm)
        motor = delta("motor")
        pose = delta("pose")
        if motor.max() < 1e-6 or pose.max() < 1e-7:
            raise ValueError("Intervention did not reach the body: "+arm)
        result[arm] = dict(peak_motor_delta=float(motor.max()),
                           peak_pose_delta=float(pose.max()))
    return result


def measure(project, choice):
    from volumes.field_board import relay_board
    board = relay_board(json.loads((ROOT/"volumes/boards/relay.json").read_bytes()))
    channel = tuple(project.OBJECTIVES).index(choice)
    if len(project.OBJECTIVES) != 2:
        raise ValueError("Colony requires exactly two sense channels")
    raw, summary = {}, {}
    for seed in SEEDS:
        with colony(seed) as (info, signal):
            rows = {arm: trial(project.Body(seed), board, signal, channel ^ (arm == "swap"), arm)
                    for arm in ARMS}
        raw[str(seed)] = dict(development=info, trials=rows)
        summary[str(seed)] = dict(interventions=check(rows, info),
                                  pelvis_x=rows["live"][-1]["pose"][0],
                                  links=info["links"], cells=info["stages"][-1])
    evidence = dict(choice=choice, results=summary, trace_sha256=digest(raw),
                    relay=board["part"]["id"], ticks=TICKS,
                    limits="Spring support. Pre-motion development. Influence only. Walking untested.")
    return evidence, raw
