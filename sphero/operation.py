"""Local body history, fixed-input audits and pulse forecasts. No motor port."""

import argparse
import hashlib
import itertools
import json
import math
import sqlite3
import subprocess
import time
from functools import lru_cache
from pathlib import Path
from statistics import median

from pandora import needs


def identity(session):
    key = [session["model"], session["address"].strip().casefold()]
    if not all(key):
        raise ValueError("Missing body identity")
    return hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]


def moving(command):
    return any(command.get("applied", {}).get(k, 0) for k in ("speed", "left", "right"))


def pulses(rows, threshold):
    """Emit a command edge and an independent two-sample travel confirmation."""
    by_frame = {
        c["frame"]: c for c in rows if c["event"] == "command" and c.get("sent")
    }
    active = False
    origin = None
    consecutive = 0
    for r in rows:
        if r["event"] != "sample":
            continue
        xy = r["sample"]["position"]
        distance = math.dist(xy, origin) * 1000 if origin is not None else 0
        consecutive = consecutive + 1 if distance > threshold else 0
        confirmed = consecutive == 2
        if confirmed:
            origin = None
        command = by_frame.get(r["frame"])
        edge = bool(command and moving(command) and not active)
        if command:
            active = moving(command)
        if edge:
            origin = xy
            consecutive = 0
        yield [edge, confirmed]


def summarize(rows, baseline=0):
    session = rows[0]
    mode = session["mode"]
    samples = [r for r in rows if r["event"] == "sample"]
    power = next((r for r in reversed(rows) if r["event"] == "power"), {})
    times = [r["host_t"] for r in samples]
    gaps = [b - a for a, b in itertools.pairwise(times)]
    positions = [r["sample"]["position"] for r in samples]
    speeds = [math.hypot(*r["sample"]["velocity"]) for r in samples]
    if any(
        not math.isfinite(x)
        for x in times + speeds + [v for xy in positions for v in xy]
    ):
        raise ValueError("Nonfinite body recording")
    threshold = max(2.0, 4 * baseline)
    signals = list(pulses(rows, threshold))
    confirmed = any(c for _, c in signals)
    sent = [r for r in rows if r["event"] == "command" and r.get("sent")]
    powered = [r for r in sent if moving(r)]
    failed = any(r["event"] == "failure" for r in rows)
    stable = bool(gaps and min(gaps) > 0 and max(gaps) < 0.4)
    stopped = any(r["event"] == "stop" for r in rows)
    state = power.get("state", "UNKNOWN")
    result = {
        "mode": mode,
        "battery": state,
        "volts": power.get("voltage"),
        "charger": power.get("charger", "UNKNOWN"),
        "power_ok": power.get("allowed", False),
        "samples": len(times),
        "median_ms": round(1000 * median(gaps), 2) if gaps else None,
        "max_gap_ms": round(max(gaps) * 1000, 2) if gaps else None,
        "fresh": stable,
        "pitch": round(samples[-1]["raw"]["attitude"]["pitch"], 2) if samples else None,
        "peak_mm": round(
            max((math.dist(xy, positions[0]) * 1000 for xy in positions), default=0), 4
        ),
        "peak_mm_s": round(max(speeds, default=0) * 1000, 3),
        "threshold_mm": threshold,
        "powered": len(powered),
        "stop_requested": stopped,
        "response": "travel observed"
        if confirmed
        else "unverified"
        if powered
        else "no drive",
        "failed": failed,
        "hypotheses": [],
        "calibration": None,
    }
    if samples:
        result["orientation"] = samples[-1]["raw"]["attitude"]
        result["last_speed_mm_s"] = round(speeds[-1] * 1000, 3)
    result["intention"] = {
        "pulse": "Measure drive response",
        "observe": "Establish still baseline",
        "deploy": "Execute direct motor board",
        "controller": "Follow heading commands",
    }[mode]
    result["effort_units_seconds"] = (
        round(
            sum(
                (
                    abs(c["motor"])
                    if "motor" in c
                    else (abs(c["applied"]["left"]) + abs(c["applied"]["right"])) / 2
                )
                * (d["send_t"] - c["send_t"])
                for c, d in itertools.pairwise(sent)
                if moving(c) and "send_t" in c and "send_t" in d
            ),
            4,
        )
        if len(sent) > 1
        else None
    )
    if mode == "pulse" and len(powered) == 1:
        start = powered[0]
        end = next(
            (r for r in sent if r["frame"] > start["frame"] and not moving(r)), None
        )
        if end and times and start.get("send_t") and end.get("send_t"):
            a, b = start["send_t"], end["send_t"]
            after = [i for i, t in enumerate(times) if t >= b]
            settled = next(
                (
                    i
                    for i in after
                    if i + 2 < len(times) and max(speeds[i : i + 3]) < 0.01
                ),
                None,
            )
            result["pulse_ms"] = round((b - a) * 1000, 2)
            result["settle_ms"] = (
                round((times[settled] - b) * 1000, 2)
                if confirmed and settled is not None
                else None
            )
            if (
                stable
                and stopped
                and not failed
                and 0 < b - a <= times[-1] - a <= 6
                and len(after) >= 3
            ):
                result["calibration"] = {
                    "speed": start["applied"]["speed"],
                    "units": start["motor"],
                    "heading": start["heading_degrees"],
                    "duration": b - a,
                    "horizon": times[-1] - a,
                }
    if powered and not confirmed:
        result["hypotheses"] = [
            "short or weak drive",
            "contact or traction",
            "locator error",
        ]
        if not result["power_ok"]:
            result["hypotheses"].insert(0, "insufficient power")
    if not result["power_ok"]:
        question = "Check battery and charger state off the cradle before motion."
    elif failed or not stable:
        question = "Repeat stationary telemetry and check the connection."
    elif powered and not stopped:
        question = "Check the physical stop and inspect the interrupted session."
    elif powered and not confirmed:
        question = "Compare locator readings with an external position mark before changing effort."
    elif mode == "pulse" and not result["calibration"]:
        question = "Review the pulse timing and stop evidence."
    elif mode == "observe":
        question = (
            "Compare still drift with a separate operator-authorised calibration."
        )
    else:
        question = "Check repeatability against a fresh recording."
    result["next"] = question
    return result


def estimate(calibration, scale=1):
    values = [calibration[k] for k in ("speed", "duration", "horizon")]
    return float(
        subprocess.check_output(
            [
                "node",
                str(Path(__file__).with_name("pulse_twin.mjs")),
                *map(str, values),
                str(scale),
            ],
            text=True,
            timeout=10,
        )
    )


def forecast(report, previous, simulator=estimate):
    c = report["calibration"]
    if not c:
        return
    matches = []
    for old in previous:
        other = old.get("calibration")
        if (
            other
            and old.get("fit")
            and other["units"] == c["units"]
            and other["heading"] == c["heading"]
            and other["speed"] == c["speed"]
        ):
            matches.append(old["fit"])
    nominal = simulator(c)
    scale = median(matches) if matches else 1
    predicted = simulator(c, scale) if matches else nominal
    actual = report["peak_mm"]
    report["forecast"] = {
        "prior_trials": len(matches),
        "scale": scale,
        "nominal_mm": nominal,
        "predicted_mm": predicted,
        "error_mm": abs(actual - predicted),
        "nominal_error_mm": abs(actual - nominal),
    }
    if (
        nominal > 0
        and report["power_ok"]
        and report["response"] == "travel observed"
        and report["settle_ms"] is not None
    ):
        report["fit"] = max(0.25, min(2, actual / nominal))


def records(db, body):
    return [
        json.loads(r[0])
        for r in db.execute(
            "SELECT report FROM body_runs WHERE body=? ORDER BY seq", (body,)
        )
    ]


def prepare(db):
    db.execute(
        "CREATE TABLE IF NOT EXISTS body_names(body TEXT PRIMARY KEY, nickname TEXT UNIQUE COLLATE NOCASE)"
    )
    db.execute("""CREATE TABLE IF NOT EXISTS body_runs(
        seq INTEGER PRIMARY KEY, body TEXT, digest TEXT UNIQUE, report TEXT)""")


def nickname(db, body):
    row = db.execute("SELECT nickname FROM body_names WHERE body=?", (body,)).fetchone()
    return row[0] if row else None


def rename(db, body, name):
    name = name.strip()
    if not name or len(name) > 40 or not name.isprintable() or not records(db, body):
        raise ValueError("Choose a recorded body and a short printable name")
    with db:
        db.execute(
            """INSERT INTO body_names VALUES(?,?)
            ON CONFLICT(body) DO UPDATE SET nickname=excluded.nickname""",
            (body, name),
        )
    return {"body": body, "nickname": name}


def observer(db, body, rows, threshold):
    """Replay the last qualified observer on the selected body only."""
    for (data,) in db.execute(
        "SELECT data FROM events WHERE kind='motion observer' ORDER BY seq DESC"
    ):
        record = json.loads(data)
        if record["body"] == body and record["qualified"]:
            from pandora.development import run
            from volumes import artifacts

            board = record["artifact"]
            artifacts.verify(board)
            signals = list(pulses(rows, threshold))
            return {
                "board": board["sha256"][:12],
                "pending": run(board["payload"]["cases"][0]["program"], signals),
            }
    return None


@lru_cache(maxsize=1)
def local_database():
    return needs.location().resolve()


def dashboard(rows, raw):
    """Read only the selected recording and its aggregate comparison."""
    path = local_database()
    report = None
    active = None
    alias = None
    if path.is_file():
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)
        try:
            if rows[0].get("address") and rows[0].get("model"):
                alias = nickname(db, identity(rows[0]))
            row = db.execute(
                "SELECT report FROM body_runs WHERE digest=?",
                (hashlib.sha256(raw).hexdigest(),),
            ).fetchone()
            if row:
                report = json.loads(row[0])
                active = observer(db, report["body"], rows, report["threshold_mm"])
        except sqlite3.OperationalError:
            pass
        finally:
            db.close()
    report = report or summarize(rows)
    keys = (
        "mode",
        "battery",
        "volts",
        "charger",
        "power_ok",
        "samples",
        "median_ms",
        "pitch",
        "peak_mm",
        "response",
        "next",
        "hypotheses",
        "previous",
        "forecast",
        "need",
        "stop_requested",
    )
    return {k: report.get(k) for k in keys} | {"observer": active, "nickname": alias}


def review(path):
    raw = Path(path).read_bytes()
    rows = [json.loads(line) for line in raw.splitlines()]
    if not rows or rows[0].get("event") != "session":
        raise ValueError("Missing session")
    session = rows[0]
    body = identity(session)
    digest = hashlib.sha256(raw).hexdigest()
    with needs.database() as db:
        prepare(db)
        previous = records(db, body)
        for old in previous:
            if old["digest"] == digest:
                return old | {"nickname": nickname(db, body)}
        baseline = max(
            (
                r["peak_mm"]
                for r in previous
                if r["mode"] == "observe"
                and r["fresh"]
                and not r["failed"]
                and not r["powered"]
            ),
            default=0,
        )
        report = summarize(rows, baseline)
        if report["mode"] == "pulse":
            report["observer"] = observer(db, body, rows, report["threshold_mm"])
        report.update(
            body=body,
            model=session["model"],
            name=session["name"],
            digest=digest,
            previous=len(previous),
            recorded=time.time(),
            sensors=session.get("sensors", []),
            source=str(Path(path).resolve()),
        )
        try:
            forecast(report, previous)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            report["simulation_error"] = type(exc).__name__
        if (
            report["failed"]
            or not report["fresh"]
            or not report["power_ok"]
            or (
                report["powered"]
                and (report["response"] == "unverified" or not report["stop_requested"])
            )
        ):
            obs = {
                "operation": "body observation",
                "goal": f"Verify {session['mode']} on {body}",
                "measurements": {
                    k: v
                    for k, v in report.items()
                    if k not in ("source", "name", "digest", "recorded")
                },
                "attempt": session["mode"],
            }
            report["need"] = needs.remember(
                db, obs, str(path), fingerprint="robot-" + digest
            )
            with db:
                db.execute(
                    """UPDATE needs SET state='seeking help', question=?, need=?, evidence=?, test=?
                    WHERE id=? AND state!='dormant'""",
                    (
                        report["next"],
                        "Verify body response",
                        f"{report['battery']} · {report['response']}",
                        "Fresh telemetry and physical comparison",
                        report["need"],
                    ),
                )
        with db:
            db.execute(
                "INSERT INTO body_runs(body,digest,report) VALUES(?,?,?)",
                (body, digest, json.dumps(report, allow_nan=False)),
            )
        return report | {"nickname": nickname(db, body)}


def develop(path, folder):
    """Grow a passive monitor. A qualified observer has no motor privileges."""
    from pandora import development as dev
    from pandora import hive
    from volumes import artifacts

    report = review(path)
    if not (
        report["mode"] == "pulse"
        and report["response"] == "unverified"
        and report.get("forecast", {}).get("nominal_mm", 0) > report["threshold_mm"]
    ):
        raise ValueError("Need a failed measured pulse and a travelling reference")
    rows = [json.loads(line) for line in Path(path).read_bytes().splitlines()]
    signals = list(pulses(rows, report["threshold_mm"]))
    if not any(a for a, b in signals) or any(b for a, b in signals):
        raise ValueError("Expected one unresolved drive")
    folder.mkdir(parents=True, exist_ok=False)
    names = ["drive", "travel"]
    # Two explicitly labelled training excerpts. Only the first is physical.
    observation = {
        "goal": "Show pending while a drive has no measured travel. Target zero mismatches.",
        "operation": "motion evidence",
        "expected": {"mismatches": 0},
        "measurements": {
            "mismatches": 1,
            "observed_mm": report["peak_mm"],
            "nominal_twin_mm": report["forecast"]["nominal_mm"],
            "trace": [
                {"event": "drive", "backlog": "seeking help", "source": "recorded"},
                {"event": None, "backlog": "seeking help", "source": "recorded"},
                {"event": "travel", "backlog": "resolved", "source": "reference"},
                {"event": None, "backlog": "resolved", "source": "reference"},
            ],
        },
    }
    source = {
        "model": hive.MODEL,
        "model_hash": hive.model_hash(),
        "body": report["body"],
        "digest": report["digest"],
        "need": report["need"],
        "observation": observation,
        "signals": signals,
        "threshold_mm": report["threshold_mm"],
    }
    hive.save(folder, "source", source)
    reader = dev.Recorder(folder, hive.consult)
    result = dev.develop_indicator(
        observation,
        names,
        0,
        list(dev.PARTS),
        reader,
        lambda dna: hive.save(folder, "genome", dna),
    )
    artifact = result.get("qualification", {}).get("artifact")
    if artifact:
        artifacts.verify(artifact)
        program = artifact["payload"]["cases"][0]["program"]
        replay = dev.run(program, signals)
        reference = dev.run(program, signals + [[False, True], [False, False]])
        if not replay[-1] or reference[-1]:
            raise ValueError("Indicator failed replay")
        result["receiver"] = {"recorded": replay, "synthetic_closure": reference[-2:]}
    hive.save(folder, "result", result)
    with needs.database() as db, db:
        record = {
            "body": report["body"],
            "path": str(folder.resolve()),
            "digest": report["digest"],
            "qualified": bool(artifact),
            "evidence": artifacts.digest([source, reader.calls, result]),
        }
        if artifact:
            record["artifact"] = artifact
        needs.event(db, report["need"], "motion observer", record)
    return {
        "qualified": bool(artifact),
        "rounds": len(result["rounds"]),
        "need": report["need"],
        "physical_status": "unresolved",
        "folder": str(folder),
    }


def verify(path, folder):
    """Rebuild the genetic search and compare the receiver with the source recording."""
    from pandora import development as dev
    from volumes import artifacts

    source = artifacts.read(folder / "source.json")
    raw = path.read_bytes()
    rows = [json.loads(line) for line in raw.splitlines()]
    signals = list(pulses(rows, source["threshold_mm"]))
    if (
        source["digest"] != hashlib.sha256(raw).hexdigest()
        or source["body"] != identity(rows[0])
        or signals != source["signals"]
    ):
        raise ValueError("Recording or event extraction changed")
    calls = []

    def replay(role, prompt, limit, **options):
        row = artifacts.read(folder / f"call-{len(calls) + 1}.json")
        if (row["role"], row["prompt"], row["limit"], row.get("grammar")) != (
            role,
            prompt,
            limit,
            options.get("grammar"),
        ):
            raise ValueError("Changed observer prompt")
        calls.append(row)
        if "error" in row:
            raise ValueError(row["error"])
        return row["raw"]

    def frozen(dna):
        if dna != artifacts.read(folder / "genome.json"):
            raise ValueError("Changed observer genome")

    result = dev.develop_indicator(
        source["observation"], ["drive", "travel"], 0, list(dev.PARTS), replay, frozen
    )
    board = result.get("qualification", {}).get("artifact")
    if board:
        artifacts.verify(board)
        program = board["payload"]["cases"][0]["program"]
        result["receiver"] = {
            "recorded": dev.run(program, signals),
            "synthetic_closure": dev.run(
                program, signals + [[False, True], [False, False]]
            )[-2:],
        }
    if len(calls) != len(list(folder.glob("call-*.json"))) or artifacts.digest(
        artifacts.read(folder / "result.json")
    ) != artifacts.digest(result):
        raise ValueError("Changed observer evidence")
    return {
        "qualified": bool(board),
        "passed": result.get("qualification", {}).get("passed"),
        "receiver": result.get("receiver"),
        "evidence": artifacts.digest([source, calls, result]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("review").add_argument("paths", type=Path, nargs="+")
    sub.add_parser("profile").add_argument("body", nargs="?")
    name = sub.add_parser("name")
    name.add_argument("body")
    name.add_argument("nickname")
    grow = sub.add_parser("develop")
    grow.add_argument("path", type=Path)
    grow.add_argument("--out", required=True, type=Path)
    check = sub.add_parser("verify")
    check.add_argument("path", type=Path)
    check.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.action == "verify":
        result = verify(args.path, args.folder)
    elif args.action == "name":
        with needs.database() as db:
            prepare(db)
            result = rename(db, args.body, args.nickname)
    elif args.action == "develop":
        result = develop(args.path, args.out)
    elif args.action == "review":
        result = [review(path) for path in args.paths]
    else:
        with needs.database() as db:
            prepare(db)
            result = {}
            for (key,) in db.execute("SELECT DISTINCT body FROM body_runs"):
                if args.body and args.body not in (key, nickname(db, key)):
                    continue
                history = records(db, key)
                bolt = history[-1]["model"] == "Sphero BOLT"
                result[key] = {
                    "nickname": nickname(db, key),
                    "runs": history,
                    "sensors": history[-1]["sensors"],
                    "interfaces": ["roll"] + (["left/right"] if bolt else []),
                    "observed_modes": sorted({r["mode"] for r in history}),
                    "calibration_pulses": sum("fit" in r for r in history),
                }
    print(json.dumps(result, indent=2))
    if args.action == "develop" and not result["qualified"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
