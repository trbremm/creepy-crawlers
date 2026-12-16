"""One offline decision per T1 audit. Only a separate local release can contact T1."""

import argparse
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

from sphero import operation
from volumes import engine, genome

from . import creature, hive, needs, t1_policy, t1_search, workbench
from .development import Recorder, run

OP = "pandora/t1.py"
ROOT = creature.ROOT
SOURCES = (
    OP,
    "pandora/t1_policy.py",
    "pandora/t1_search.py",
    "pandora/development.py",
    "pandora/workbench.py",
    "sphero/operation.py",
    "sphero/hardware.py",
    "sphero/power.py",
    "volumes/genome.py",
    "docs/sphero/twin.mjs",
    "pandora/t1_twin.mjs",
)
INTENT = "Finish at a different position after settling."
# Generic threshold and delay primitives. The local model supplies every parameter.
SENSORS = ("radius_mm", "speed_mm_s", "pitch_degrees")
CUTS = ("swap", "cross_cut", "volume_cut")


def history():
    with needs.database() as db:
        row = db.execute("SELECT body FROM body_names WHERE nickname='T1'").fetchone()
        if not row:
            raise ValueError("Name the recorded BOLT T1 first")
        body = row[0]
        ids = [
            (seq, digest) for seq, key, digest, _ in workbench.runs(db) if key == body
        ]
    records = []
    for seq, digest in reversed(ids):
        _, session, raw = workbench.recording(seq)
        if session["model"] != "Sphero BOLT" or operation.identity(session) != body:
            raise ValueError("T1 identity mismatch")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Changed recording")
        records.append(dict(id=seq, digest=digest))
    return dict(body=body, records=records)


def sense(rows):
    samples = [r for r in rows if r["event"] == "sample"]
    origin = samples[0]["sample"]["position"]
    result = []
    for r in samples:
        s = r["sample"]
        result.append(
            dict(
                t=s["t"],
                radius_mm=1000 * math.dist(origin, s["position"]),
                speed_mm_s=1000 * math.hypot(*s["velocity"]),
                pitch_degrees=abs(r["raw"]["attitude"]["pitch"]),
                position=s["position"],
                velocity=s["velocity"],
                acceleration=s["acceleration"],
                attitude=r["raw"]["attitude"],
                previous=s["command"],
            )
        )
    return result


def examples(source):
    valid, excluded, baseline = [], [], None
    for item in source["records"]:
        seq = item["id"]
        _, session, raw = workbench.recording(seq)
        if (
            operation.identity(session) != source["body"]
            or hashlib.sha256(raw).hexdigest() != item["digest"]
        ):
            raise ValueError("Unbound T1 recording")
        rows = [json.loads(line) for line in raw.splitlines()]
        r = operation.summarize(rows, baseline or 0)
        if r["failed"] or not r["fresh"] or not r["power_ok"]:
            excluded.append(seq)
            continue
        if r["mode"] == "observe" and not r["powered"]:
            baseline = max(baseline or 0, r["peak_mm"])
        elif r["mode"] == "pulse" and r["calibration"] and r["stop_requested"]:
            c = r["calibration"]
            valid.append(
                dict(
                    id=seq,
                    units=c["units"],
                    duration_ms=round(1000 * c["duration"]),
                    volts=r["volts"],
                    prior_observer=r["response"],
                    heading=c["heading"],
                    frames=sense(rows),
                )
            )
        else:
            excluded.append(seq)
    if not valid or baseline is None:
        raise ValueError(
            "Need a powered, stopped pulse and a healthy stationary baseline"
        )
    return valid, excluded, baseline


def compile_reader(dna):
    # Lower a temporal vote into the existing scalar compiler.
    sensor, cut, taps, votes = dna
    if sensor not in SENSORS or not (1 <= cut <= 10 and 1 <= votes <= taps <= 8):
        raise ValueError("Invalid temporal gene")
    n, lit = genome.node, lambda v: {"value": v}
    nodes = {"sample": n("threshold", "@x", lit(cut), lit(1))}
    total = "sample.out"
    for i in range(1, taps):
        nodes[f"s{i}"] = n("add", total, genome.link("sample", 0, i))
        total = f"s{i}.out"
    nodes["vote"] = n("threshold", total, lit(votes), lit(1))
    nodes["answer"] = n("nonzero", "vote.out")
    module = dict(
        inputs={"x": "scalar"},
        nodes=nodes,
        outputs={"flag": dict(type="flag", source="answer.out")},
    )
    return engine.Compiler(
        dict(version=1, entry="read", modules={"read": module}, cases=[])
    ).build(prune_dead=True)


def readout(dna, frames):
    return run(compile_reader(dna), [[round(f[dna[0]] * 1000) / 1000] for f in frames])


def score(frames, baseline):
    # Independent assessor only. Never sent to the planner.
    tail = frames[-4:]
    return (
        len(tail) == 4
        and tail[-1]["t"] - tail[0]["t"] >= 0.24
        and all(
            f["radius_mm"] > max(2, 4 * baseline) and f["speed_mm_s"] < 10 for f in tail
        )
    )


def describe(trial):
    frames = trial["frames"]
    return {k: v for k, v in trial.items() if k != "frames"} | {
        "peak_mm": round(max(f["radius_mm"] for f in frames), 3),
        "last_mm": round(frames[-1]["radius_mm"], 3),
        "distance_mm_over_time": [round(f["radius_mm"], 2) for f in frames],
    }


def alternatives(items):
    return " | ".join(json.dumps(str(v)) for v in items)


def develop(ask, goal, observations, baseline):
    observations = observations[-6:]
    data = json.dumps(
        dict(
            owner=goal,
            intention=INTENT,
            still_drift_mm=baseline,
            recordings=list(map(describe, observations)),
        )
    )
    gap = ask(
        "Identify one missing measurement capability. Explain the disagreement between "
        "the prior observer and the intention. One short sentence.",
        data,
        70,
    )
    rule = (
        'root ::= sensor " " cutoff " " vote\nsensor ::= '
        + alternatives(SENSORS)
        + "\ncutoff ::= "
        + alternatives(range(1, 11))
        + "\nvote ::= "
        + alternatives(f"{i} {j}" for i in range(1, 9) for j in range(1, i + 1))
    )
    answer = ask(
        "Design a sensor gene to address this gap. It reads a nonnegative sensor. "
        "Output sensor, cutoff, window length in samples, required count at or above cutoff. "
        "Choose radius_mm, speed_mm_s or pitch_degrees. Cutoff 1..10, window 1..8, "
        "count 1..window. Its last output should say whether the intention was met.",
        data + "\nGap: " + gap,
        38,
        grammar=rule,
    )
    name, *numbers = answer.split()
    dna = [name, *map(int, numbers)]
    compile_reader(dna)
    return gap, dna, rule


def motor_table():
    from volumes.field_board import relay_board
    from volumes.portable import FieldRunner

    board = relay_board(json.loads((ROOT / "volumes/boards/relay.json").read_bytes()))
    inputs = [[i / 500, 0] for i in range(31)]
    with creature.colony(11) as (info, signal):
        table = {}
        for arm in ("live", *CUTS):
            values = signal(inputs, int(arm == "swap"), arm == "cross_cut")
            cells = []
            for v in values:
                relay = FieldRunner(board)
                field = [relay.step({"signal": v})["first"] for _ in range(4)]
                drive = 0 if arm == "volume_cut" else field[-1]
                cells.append(
                    dict(colony=v, field=field, units=round(30 * max(0, min(1, drive))))
                )
            table[arm] = cells
    return dict(development=info, relay=board["part"]["id"], inputs=inputs, table=table)


def twin(units, duration, drag):
    return json.loads(
        subprocess.check_output(
            [
                "node",
                str(ROOT / "pandora/t1_twin.mjs"),
                str(units),
                str(duration),
                str(drag),
            ],
            timeout=10,
        )
    )


def action(plan):
    return plan["units"], plan["duration_ms"]


def trial(ask, goal, source):
    records, excluded, baseline = examples(source)
    gap, first, schema = develop(ask, goal, records, baseline)
    # Hold the early path fixed and replace only the recovery with a stationary endpoint.
    strongest = max(records, key=lambda x: describe(x)["peak_mm"])
    original = strongest["frames"]
    top = max(range(len(original)), key=lambda i: original[i]["radius_mm"])
    held = original[: top + 1] + [
        dict(original[top], t=f["t"], speed_mm_s=0, velocity=[0, 0])
        for f in original[top + 1 :]
    ]
    lessons = [(frames, score(frames, baseline)) for frames in (original, held)]
    dna, rounds = t1_policy.fit(ask, first, schema, readout, lessons)
    dna = t1_search.repair(ask, SENSORS, readout, lessons, rounds)
    motor = motor_table()
    table = motor["table"]
    signals, comparisons = [], []
    for trial_data in records:
        frames = trial_data["frames"]
        flags = readout(dna, frames)
        signals.append(
            dict(
                units=trial_data["units"],
                ms=trial_data["duration_ms"],
                result=flags[-1],
            )
        )
        comparisons.append(
            describe(trial_data) | dict(flags=flags, assessed=score(frames, baseline))
        )
    policy = t1_policy.develop(ask, goal, INTENT, table["live"], signals, dna)
    program = t1_policy.compile_policy(policy)

    def choose(signals):
        return t1_policy.decide(program, table["live"], signals)

    plan = choose(signals)
    rationale = ask(
        "State what this particular proposal tests and a future observation that could refute it. "
        "Two short sentences. This experiment has not run on hardware.",
        json.dumps(dict(intention=INTENT, sensor=dna, evidence=signals, proposal=plan)),
        90,
    )
    yield_record = dict(
        goal=goal,
        gap=gap,
        gene=dna,
        rounds=rounds,
        policy=policy,
        observations=comparisons,
        excluded=excluded,
        proposal=plan,
        hypothesis=rationale,
        baseline=baseline,
    )
    if isinstance(ask, Recorder):
        print(json.dumps(dict(gene=dna, proposal=plan)), flush=True)

    matched = dict(
        recorded=readout(dna, original)[-1],
        held=readout(dna, held)[-1],
        expected=[score(original, baseline), score(held, baseline)],
    )
    variations = {
        "erased": [],
        "sensor_cut": [dict(s, result=None) for s in signals],
        "outcome_swap": [
            dict(s, result=other["result"])
            for s, other in zip(signals, reversed(signals))
        ],
        "held": [
            dict(s, result=matched["held"]) if r is strongest else s
            for s, r in zip(signals, records)
        ],
    }
    controls = {k: choose(v) for k, v in variations.items()}
    changed = {k: action(p) != action(plan) for k, p in controls.items()}
    effects = {}
    for arm in table:
        units = table[arm][plan["activation"]]["units"]
        frames = twin(units, plan["duration_ms"], 0.24)
        effects[arm] = dict(units=units, end_mm=frames[-1]["radius_mm"])
    worlds = {}
    for drag in (0.24, 2.4):
        frames = twin(*action(plan), drag)
        result = None if dna[0] == "pitch_degrees" else readout(dna, frames)[-1]
        feedback = dict(
            units=plan["units"],
            ms=plan["duration_ms"],
            result=result,
            source="simulation",
        )
        worlds[str(drag)] = dict(
            end_mm=frames[-1]["radius_mm"],
            assessed=score(frames, baseline),
            sensor=result,
            next=choose(signals + [feedback]),
        )
    # Fresh synthetic probes, kept out of the repair prompts.
    probes = {}
    for case, distances in {
        "return": [0, 4, 4, 0, 0, 0, 0],
        "stay": [0, 4, 4, 4, 4, 4, 4],
        "drift": [0, 0.1, 0.1, 0.2, 0.3, 0.2, 0.1],
    }.items():
        samples = [
            dict(t=i * 0.1, radius_mm=d, speed_mm_s=0, pitch_degrees=0)
            for i, d in enumerate(distances)
        ]
        probes[case] = dict(
            expected=score(samples, baseline), observed=readout(dna, samples)[-1]
        )
    valid = (
        all(p["expected"] == p["observed"] for p in probes.values())
        and matched["expected"] == [False, True]
        and not matched["recorded"]
        and matched["held"]
        and all(x["assessed"] == x["flags"][-1] for x in comparisons)
    )
    path = (
        effects["live"]["units"] > 0
        and all(effects[k]["units"] == 0 for k in CUTS)
        and effects["live"]["end_mm"] > 0
    )
    review = ask(
        "Independently review this evidence. Which limitation remains? "
        "Distinguish simulation from physical action. Two short sentences.",
        json.dumps(
            dict(
                proposal=plan,
                gene=dna,
                observed=signals,
                matched=matched,
                changes=changed,
                simulation=worlds,
            )
        ),
        96,
    )
    return yield_record | dict(
        probes=probes,
        matched=matched,
        controls=controls,
        changed=changed,
        reader_passed=valid,
        field_effect=path,
        effects=effects,
        simulation=worlds,
        review=review,
        physical="untried",
        motor=motor,
        program=dict(reader=compile_reader(dna), policy=program),
    )


def grow(goal, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    context = dict(
        request=goal,
        operation=OP,
        model=hive.MODEL,
        model_sha256=hive.model_hash(),
        sources=creature.sources(sys.modules[__name__]),
        source=history(),
    )
    hive.save(folder, "request", context)
    reader = Recorder(folder, hive.consult)
    result = trial(reader, goal, context["source"])
    hive.save(folder, "evidence", result)
    receipt = creature.digest([context, reader.calls, result])
    hive.save(folder, "verified", dict(digest=receipt))
    verify(folder)
    publish(folder, result, receipt)
    return result


def verify(folder):
    folder = Path(folder)

    def read(key):
        return json.loads((folder / (key + ".json")).read_bytes())

    context = read("request")
    if (
        context["operation"] != OP
        or context["model"] != hive.MODEL
        or context["model_sha256"] != hive.model_hash()
        or context["sources"] != creature.sources(sys.modules[__name__])
    ):
        raise ValueError("T1 supplier changed")
    calls = []

    def replay(role, prompt, limit, **options):
        row = read(f"call-{len(calls) + 1}")
        if row != dict(
            role=role, prompt=prompt, limit=limit, raw=row["raw"], **options
        ):
            raise ValueError("T1 hive prompt changed")
        calls.append(row)
        return row["raw"]

    result = trial(replay, context["request"], context["source"])
    digest = creature.digest([context, calls, result])
    if read("verified") != {"digest": digest} or creature.digest(
        read("evidence")
    ) != creature.digest(result):
        raise ValueError("T1 audit mismatch")
    return dict(
        digest=digest,
        replay="verified",
        reader=result["reader_passed"],
        field=result["field_effect"],
        changed=result["changed"],
        proposal=result["proposal"],
        physical="untried",
    )


def publish(folder, result, digest):
    summary = {k: v for k, v in result.items() if k not in ("program", "motor")}
    obs = dict(
        goal=result["goal"],
        operation=OP,
        attempt=result["hypothesis"],
        measurements=summary,
        expected={"intention": INTENT},
    )
    with needs.database() as db:
        key = needs.remember(db, obs, str(folder.resolve()))
        with db:
            needs.event(db, key, "T1 proposal", dict(digest=digest, summary=summary))
            db.execute(
                "UPDATE needs SET state='seeking help',need=?,question=?,test=?,evidence=? WHERE id=?",
                (result["gap"], result["review"], result["hypothesis"], digest, key),
            )
    print(
        json.dumps(
            dict(
                need=key,
                digest=digest,
                review=result["review"],
                changed=result["changed"],
            )
        )
    )


def release(folder, confirmation):
    """Single-use local CLI. Explicit owner approval is required for every physical trial."""
    folder = Path(folder)
    receipt = verify(folder)
    source = json.loads((folder / "request.json").read_bytes())["source"]
    if source != history() or receipt["digest"] != confirmation:
        raise ValueError("Stale proposal or approval mismatch")
    if not receipt["reader"] or not receipt["field"] or not receipt["changed"]["held"]:
        raise ValueError("Offline qualification incomplete")
    units, ms = action(receipt["proposal"])
    if not (1 <= units <= 30 and ms in (100, 200, 300)):
        raise ValueError("No bounded pulse")
    _, session, _ = workbench.recording(source["records"][-1]["id"])
    with needs.database() as db, db:
        row = db.execute(
            "SELECT id,data FROM events WHERE kind='T1 proposal' ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        if not row or json.loads(row["data"])["digest"] != confirmation:
            raise ValueError("Proposal superseded")
        needs.event(db, row["id"], "T1 release", receipt, "T1-release-" + confirmation)
    python = (
        ROOT
        / ".venv"
        / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    )
    subprocess.run(
        [
            str(python),
            "-B",
            "-m",
            "sphero.hardware",
            "pulse",
            "--arm",
            "--address",
            session["address"],
            "--pulse-units",
            str(units),
            "--pulse-ms",
            str(ms),
            "--out",
            str(folder.resolve() / "physical.jsonl"),
        ],
        cwd=ROOT,
        check=True,
    )
    report = operation.review(folder / "physical.jsonl")
    if (
        report["body"] != source["body"]
        or not report["calibration"]
        or not report["power_ok"]
    ):
        raise ValueError(
            "No complete physical outcome. Inspect the trace before another trial."
        )
    evidence = json.loads((folder / "evidence.json").read_bytes())
    frames = sense(
        [
            json.loads(line)
            for line in (folder / "physical.jsonl").read_bytes().splitlines()
        ]
    )
    signal = readout(evidence["gene"], frames)[-1]
    proposed = t1_policy.decide(
        evidence["program"]["policy"],
        evidence["motor"]["table"]["live"],
        [{"result": signal}],
    )
    hive.save(
        folder,
        "outcome",
        dict(
            digest=report["digest"],
            prediction=receipt["proposal"]["prediction"],
            assessed=score(frames, evidence["baseline"]),
            sensor=signal,
            frozen_next=proposed,
        ),
    )
    grow(json.loads((folder / "request.json").read_bytes())["request"], folder / "next")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Release one reviewed T1 proposal locally"
    )
    parser.add_argument("folder")
    parser.add_argument("--approve-one-pulse", required=True)
    args = parser.parse_args()
    release(args.folder, args.approve_one_pulse)
