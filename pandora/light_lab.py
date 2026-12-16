"""Offline light experiments. No hardware runner or approval path."""

import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import median
import subprocess
import sys

from volumes import genome, engine
from sphero.light import reading
from . import creature, hive, needs, t1, workbench
from .development import Recorder

OP = "pandora/light_lab.py"
ROOT = creature.ROOT
SOURCES = (
    OP,
    "pandora/light_world.mjs",
    "pandora/light_mind.mjs",
    "pandora/light_trials.mjs",
    "pandora/t1.py",
    "sphero/light.py",
    "pandora/workbench.py",
    "docs/sphero/twin.mjs",
    "volumes/genome.py",
    "volumes/engine.mjs",
    "pandora/development.py",
)
GROUPS = ("effort", "axes", "bend", "sequence", "timing", "interactions")
ACTIONS = (
    "wait",
    "east",
    "west",
    "north",
    "south",
    "left turn",
    "right turn",
    "out and back",
)


def recorded(source):
    trials = []
    for item in source["records"]:
        _, session, raw = workbench.recording(item["id"])
        if (
            hashlib.sha256(raw).hexdigest() != item["digest"]
            or t1.operation.identity(session) != source["body"]
        ):
            raise ValueError("Changed T1 trace")
        if "ambient_light" not in session.get("sensors", []):
            continue
        rows = [json.loads(line) for line in raw.splitlines()]
        samples = [r for r in rows if r["event"] == "sample"]
        commands = {r["frame"]: r for r in rows if r["event"] == "command"}
        if not samples or rows[-1]["event"] != "finished":
            continue
        frames = t1.sense(rows)
        for f, r in zip(frames, samples, strict=True):
            c = commands.get(r["frame"], {})
            f.update(
                light=reading(r["raw"]),
                requested=c.get("requested"),
                applied=c.get("applied"),
                sent=c.get("sent", False),
                motor=c.get("motor"),
            )
        values = [f["light"] for f in frames]

        def level(window):
            return median(window) if len(window) == 4 and None not in window else None

        trials.append(
            dict(
                id=item["id"],
                mode=session["mode"],
                frames=frames,
                start=level(values[:4]),
                end=level(values[-4:]),
                peak_mm=max(f["radius_mm"] for f in frames),
                pitch_change=frames[-1]["attitude"]["pitch"]
                - frames[0]["attitude"]["pitch"],
            )
        )
    return trials


def programs():
    # The genome grows a typed sum of products. Learned connections enter
    # as weight ports, so the exact same schedule can read all predicted ticks.
    boards = {}
    for n in range(1, 15):
        nodes = {}
        ports = {}
        for i in range(n):
            x, w = f"x{i}", f"w{i}"
            ports[x] = ports[w] = "scalar"
            nodes[f"m{i}"] = genome.node("mul", "@" + x, "@" + w)
            if i:
                nodes[f"s{i}"] = genome.node("add", out, f"m{i}.out")
            out = f"s{i}.out" if i else "m0.out"
        module = dict(
            inputs=ports,
            nodes=nodes,
            outputs={"delta": dict(type="scalar", source=out)},
        )
        boards[str(n)] = engine.Compiler(
            dict(version=1, entry="predict", modules={"predict": module}, cases=[])
        ).build(prune_dead=True)
    return boards


def menu(values):
    return " | ".join(json.dumps(s) for s in values)


def proposal(ask, goal, seed, observations):
    brief = [{k: v for k, v in row.items() if k != "frames"} for row in observations]
    options = list(GROUPS)
    grammar = (
        'root ::= first " / " strategy " / " feature\nfirst ::= '
        + menu(ACTIONS)
        + '\nstrategy ::= "variance" | "repair"\nfeature ::= '
        + menu(options)
    )
    raw = ask(
        "Design an offline investigation. Select the first virtual action, acquisition "
        "strategy (variance reduction or repairing surprising errors), and first gene "
        "to test. Genes: effort, signed axes, nonlinear bend, reversal sequence, timing, "
        "or interactions. No physical commands.",
        json.dumps(dict(goal=goal, replicate=seed, records=brief, choices=ACTIONS)),
        40,
        grammar=grammar,
    )
    first, strategy, feature = raw.split(" / ")
    if (
        first not in ACTIONS
        or strategy not in ("variance", "repair")
        or feature not in GROUPS
    ):
        raise ValueError("Invalid hive plan")
    return dict(
        first=first,
        strategy=strategy,
        order=[feature] + [k for k in options if k != feature],
    )


def simulate(payload):
    return json.loads(
        subprocess.run(
            ["node", str(ROOT / "pandora/light_trials.mjs")],
            input=json.dumps(payload, allow_nan=False),
            text=True,
            capture_output=True,
            check=True,
            timeout=90,
        ).stdout
    )


def summary(result):
    return [
        dict(
            improvement=round(r["exam"]["improvement"], 4),
            balanced=round(r["exam"]["balanced"], 4),
            changed=r["changed"],
            gene=(r["model"] or {}).get("gene", []),
        )
        for r in result["runs"]
    ]


def execute(ask, context, save):
    observations = recorded(context["source"])
    if not any(r["mode"] == "observe" and r["start"] is not None for r in observations):
        raise ValueError("No still light reference")
    baseline = median(
        r["start"]
        for r in observations
        if r["mode"] == "observe" and r["start"] is not None
    )
    motor = t1.motor_table()
    schedules = programs()
    save("observations", observations)
    save("compiled", dict(motor=motor, programs=schedules))
    evidence = []
    for seed in context["seeds"]:
        plan = proposal(ask, context["request"], seed, observations)
        payload = dict(
            seed=seed,
            plan=plan,
            baseline=baseline,
            programs=schedules,
            table=motor["table"],
        )
        result = simulate(payload)
        save(f"run-{seed}", result)
        models = [r["model"] for r in result["runs"]]
        save(f"genes-{seed}", models)
        checks = summary(result)
        print(seed, plan["first"], checks, flush=True)
        feedback = ask(
            "You are reviewing your own virtual experiments. Use the actual numbers. "
            "Improvement is relative to predicting unchanged light. Balanced is class recall averaged "
            "across four causes. Identify a limitation and ask one question that a new experiment "
            "could answer. No physical actions. At most two short sentences.",
            json.dumps(
                dict(
                    goal=context["request"],
                    results=checks,
                    targets=dict(improvement=0.25, balanced=0.8),
                    example=[
                        {
                            k: v
                            for k, v in x.items()
                            if k in ("condition", "observed", "expected", "error")
                        }
                        for x in result["runs"][0]["exam"]["data"][:4]
                    ],
                )
            ),
            100,
        )
        cuts = result["cuts"]
        route = cuts["live"]["end"] > 0.01 and all(
            cuts[k]["units"] == 0 and cuts[k]["end"] == 0 for k in t1.CUTS
        )
        metrics = [r["exam"] for r in result["runs"]]
        passed = all(
            m["improvement"] >= 0.25
            and m["balanced"] >= 0.8
            and m["removed"] > m["mae"]
            for m in metrics
        )
        passed = (
            passed
            and route
            and all(x["changed"] for x in checks)
            and result["aliases"]["answers"] == ["unknown"] * 2
        )
        evidence.append(
            dict(
                seed=seed,
                plan=plan,
                checks=checks,
                route=route,
                qualified=passed,
                review=feedback,
                trace=creature.digest(result),
            )
        )
    return dict(
        runs=evidence,
        qualified=all(e["qualified"] for e in evidence),
        physical="unverified",
    )


def grow(goal, out):
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=False)
    context = dict(
        operation=OP,
        request=goal,
        seeds=[101, 307, 509],
        source=t1.history(),
        model=hive.MODEL,
        model_hash=hive.model_hash(),
        sources=creature.sources(sys.modules[__name__]),
    )
    hive.save(folder, "request", context)
    reader = Recorder(folder, hive.consult)
    result = execute(reader, context, lambda k, v: hive.save(folder, k, v))
    hive.save(folder, "evidence", result)
    receipt = dict(
        digest=creature.digest([context, reader.calls, result]),
        qualified=result["qualified"],
        physical="unverified",
        retention="frozen models replayed",
    )
    # New process, no model calls. Regenerate every decision before publishing the local snapshot.
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "pandora.light_lab",
            str(folder.resolve()),
            receipt["digest"],
        ],
        cwd=ROOT,
        check=True,
    )
    hive.save(folder, "verified", receipt)
    return receipt


def verify(folder, expected=None):
    folder = Path(folder)

    def read(key):
        return json.loads((folder / (key + ".json")).read_bytes())

    context = read("request")
    if (
        context.get("operation") != OP
        or context["model"] != hive.MODEL
        or context["model_hash"] != hive.model_hash()
        or context["sources"] != creature.sources(sys.modules[__name__])
        or context["seeds"] != [101, 307, 509]
    ):
        raise ValueError("Light supplier changed")
    calls = []

    def replay(role, prompt, limit, **options):
        row = read(f"call-{len(calls) + 1}")
        if row != dict(
            role=role, prompt=prompt, limit=limit, raw=row["raw"], **options
        ):
            raise ValueError("Light hive prompt changed")
        calls.append(row)
        return row["raw"]

    def compare(key, data):
        if creature.digest(data) != creature.digest(read(key)):
            raise ValueError("Light replay changed " + key)

    result = execute(replay, context, compare)
    compare("evidence", result)
    compiled = read("compiled")
    for e in result["runs"]:
        seed = e["seed"]
        saved = read(f"run-{seed}")
        repeated = simulate(
            dict(
                seed=seed,
                plan=e["plan"],
                table=compiled["motor"]["table"],
                programs=compiled["programs"],
                baseline=saved["runs"][0]["env"]["baseline"],
                restore=read(f"genes-{seed}"),
            )
        )
        for old, new in zip(saved["runs"], repeated["runs"], strict=True):
            if old["exam"] != new["exam"]:
                raise ValueError("Restart changed frozen predictions")
    receipt = dict(
        digest=creature.digest([context, calls, result]),
        qualified=result["qualified"],
        physical="unverified",
        retention="frozen models replayed",
    )
    if expected is None:
        compare("verified", receipt)
    elif expected != receipt["digest"]:
        raise ValueError("Changed evidence")
    return receipt


if __name__ == "__main__":
    # A canonical module import keeps verification independent of CLI argument parsing.
    verify(sys.argv[1], sys.argv[2])
