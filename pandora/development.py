"""Bounded development from an observed gap. Replay uses recorded replies only."""

import itertools
import json
import sqlite3
import subprocess
from pathlib import Path

from volumes import artifacts, engine, robot

from . import hive, introspection, needs

PARTS = {
    "relation": ("Boolean inversion of bit on this tick", {"tree": "X"}),
    "memory": ("Boolean storage with set and clear inputs, clear takes priority", {}),
}
OP = "unresolved-request"
VARIANTS = {
    "original": (["amber", "blue"], 0, list(PARTS)),
    "reversed": (["amber", "blue"], 1, list(PARTS)),
    "renamed": (["ziv", "nup"], 0, list(PARTS)),
    "menu": (["amber", "blue"], 0, list(reversed(PARTS))),
    "removed": (["amber", "blue"], 0, ["relation"]),
    "restored": (["amber", "blue"], 0, list(PARTS)),
}


def observation(variant):
    names, start, _ = VARIANTS[variant]
    raised, solved = names[start], names[1 - start]
    # The fixture owns the request. The indicator can see only the pulses.
    with needs.database(Path(":memory:")) as db:
        key = needs.remember(db, {"goal": "Fixture request", "operation": "fixture"})
        trace = []
        for pulse in [raised, None, solved, None]:
            if pulse:
                state = "seeking help" if pulse == raised else "resolved"
                db.execute("UPDATE needs SET state=? WHERE id=?", (state, key))
                needs.event(db, key, "fixture", {"state": state})
            trace.append(
                {
                    "event": pulse,
                    "backlog": needs.get(db, key)["state"],
                    "indicator": pulse == raised,
                }
            )
    errors = sum(t["indicator"] != (t["backlog"] == "seeking help") for t in trace)
    return {
        "goal": f"Show pending whenever the backlog is seeking help. {raised} raises a "
        f"request. {solved} resolves it. Resolution wins simultaneous events. "
        "Target zero mismatches.",
        "operation": OP,
        "expected": {"mismatches": 0},
        "measurements": {"mismatches": errors, "trace": trace},
    }


def proposals(ask, obs, names, menu, feedback):
    context = {"goal": obs["goal"], "feedback": feedback}
    reflection = introspection.diagnose(dict(obs, feedback=feedback), ask)
    if reflection["status"] != "gap":
        raise ValueError("No measured gap identified")
    trace = obs["measurements"]["trace"]
    records = {
        trace[i]["event"]: [row["backlog"] for row in trace[i : i + 2]] for i in (0, 2)
    }
    # Literal JSON punctuation keeps sampling focused on four independent bits.
    prefix = json.dumps("{" + json.dumps(names[0]) + ": [")
    between = json.dumps("], " + json.dumps(names[1]) + ": [")
    grammar = (
        f'root ::= {prefix} flag ", " flag {between} flag ", " flag "]}}"'
        + chr(10)
        + 'flag ::= "true" | "false"'
    )
    examples = introspection.parse(
        ask(
            "Convert the two records to JSON arrays of booleans. Each seeking help means true. "
            "Each resolved means false. Keep the two times in order.",
            ". ".join(n + ": " + ", ".join(records[n]) for n in names)
            + (
                " Previous error: " + introspection.encode(feedback) if feedback else ""
            ),
            50,
            grammar=grammar,
        )
    )
    if set(examples) != set(names) or any(
        not isinstance(v, list) or len(v) != 2 or any(type(x) is not bool for x in v)
        for v in examples.values()
    ):
        raise ValueError("Expected two Boolean predictions per input")
    catalog = {p: PARTS[p][0] for p in menu}
    grammar = "root ::= " + " | ".join(
        json.dumps(json.dumps({"part": p})) for p in menu
    )
    choice = introspection.parse(
        ask(
            "Choose a component to produce these outputs when an event pulse is followed by silence.",
            introspection.encode(
                dict(
                    context,
                    need=reflection["need"],
                    predictions=examples,
                    available=catalog,
                )
            ),
            32,
            grammar=grammar,
        )
    )
    if choice.get("part") not in menu:
        raise ValueError("Unavailable component choice")
    return {"reflection": reflection, "examples": examples, "choice": choice}


def variants(body, part):
    """Enumerate zero or one part using only compatible named ports."""
    external = {"@" + k: v for k, v in body["inputs"].items()}

    def bindings(ports, sources):
        choices = [
            [k for k, t in sources.items() if t == unit] for unit in ports.values()
        ]
        for values in itertools.product(*choices):
            yield dict(zip(ports, values))

    for outputs in bindings(body["outputs"], external):
        yield {"genes": [], "outputs": outputs}
    shape = robot.PARTS[part]
    sources = external | {"cell." + k: v for k, v in shape.outputs.items()}
    for inputs in bindings(shape.inputs, external):
        gene = {"id": "cell", "part": part, "inputs": inputs, "params": PARTS[part][1]}
        for outputs in bindings(body["outputs"], sources):
            yield {"genes": [gene], "outputs": outputs}


def compile_gene(dna, body):
    spec = robot.scalar_board(dict(dna, cases=[]), body)
    return engine.Compiler(spec).build(prune_dead=True)


def run(program, history):
    runner = engine.Runner.from_program(program)
    return [
        runner.step(
            [
                (port[0], value)
                for port, value in zip(program["inputs"].values(), pair, strict=True)
            ]
        )[0]
        for pair in history
    ]


def search(body, part, examples):
    trials = []
    for dna in itertools.islice(variants(body, part), 64):
        program = compile_gene(dna, body)
        errors = []
        for pulses, expected in examples:
            for i, (a, b) in enumerate(
                zip(run(program, pulses), expected, strict=True)
            ):
                if a != b:
                    errors.append(
                        {"inputs": pulses[: i + 1], "actual": a, "expected": b}
                    )
                    break
        trials.append(
            {
                "genome": dna,
                "passed": len(examples) - len(errors),
                "failure": min(errors, key=lambda e: len(e["inputs"]), default=None),
            }
        )
    return trials


def training(names, obs, proposal):
    examples = []
    trace = obs["measurements"]["trace"]
    for name in names:
        index = next(j for j, t in enumerate(trace) if t["event"] == name)
        rows = trace[index : index + 2]
        pulses = [[row["event"] == n for n in names] for row in rows]
        values = proposal["examples"][name]
        for tick, value in enumerate(values):
            if value != (rows[tick]["backlog"] == "seeking help"):
                raise ValueError(
                    f"{name} trial at tick {tick + 1} contradicts the request lifecycle"
                )
        examples.append((pulses, values))
    return examples


def develop(variant, ask, freeze):
    names, start, menu = VARIANTS[variant]
    return develop_indicator(observation(variant), names, start, menu, ask, freeze)


def develop_indicator(obs, names, start, menu, ask, freeze):
    """Develop a two-event indicator against a supplied, measured lifecycle."""
    body = {"inputs": {n: "flag" for n in names}, "outputs": {"pending": "flag"}}
    rounds = []
    feedback = None
    for _ in range(3):
        attempt = {}
        rounds.append(attempt)
        try:
            proposal = proposals(ask, obs, names, menu, feedback)
            attempt["proposal"] = proposal
            examples = training(names, obs, proposal)
            trials = search(body, proposal["choice"]["part"], examples)
            attempt["trials"] = trials
            winner = next((t for t in trials if not t["failure"]), None)
            if winner:
                dna = winner["genome"]
                freeze(dna)
                return {
                    "rounds": rounds,
                    "genome": dna,
                    "qualification": qualify(dna, body, start),
                }
            best = max(trials, key=lambda t: t["passed"])
            feedback = {
                "choice": proposal["choice"],
                "failure": best["failure"],
                "ports": names,
            }
        except (ValueError, TypeError) as exc:
            if "trials" in attempt:
                raise
            feedback = {"error": str(exc)[:600]}
        attempt["feedback"] = feedback
    return {"rounds": rounds}


class Recorder:
    def __init__(self, folder, reader):
        self.folder = folder
        self.reader = reader
        self.calls = []

    def __call__(self, role, prompt, limit, **options):
        row = dict(role=role, prompt=prompt, limit=limit, **options)
        try:
            row["raw"] = self.reader(role, prompt, limit, **options)
        except (RuntimeError, OSError, subprocess.SubprocessError, ValueError) as exc:
            row["error"] = str(exc)
            raise ValueError(str(exc)) from exc
        finally:
            self.calls.append(row)
            hive.save(self.folder, f"call-{len(self.calls)}", row)
        return row["raw"]


def qualify(dna, body, start):
    names = list(body["inputs"])

    # Independent reference, used only after freezing. Last nonempty event wins.
    def reference(history):
        result = []
        last = [False, False]
        for pair in history:
            if any(pair):
                last = pair
            result.append(last[start] and not last[1 - start])
        return result

    opening = [i == start for i in range(2)]
    closing = opening[::-1]
    quiet = [False, False]
    long_run = (
        [quiet, opening, opening]
        + [quiet] * 128
        + [closing, closing, opening, [True, True], quiet]
    )
    expected = reference(long_run)
    program = compile_gene(dna, body)
    passed = 0
    failure = None
    for seq in itertools.product(
        list(itertools.product([False, True], repeat=2)), repeat=3
    ):
        actual = run(program, seq)
        if actual == reference(seq):
            passed += 1
        elif failure is None:
            failure = {"inputs": seq, "actual": actual, "expected": reference(seq)}
    result = {
        "passed": passed,
        "first_failure": failure,
        "long_run": run(program, long_run) == expected,
    }
    if passed != 64 or not result["long_run"]:
        return result
    case = {
        "name": "persistence",
        "ticks": len(long_run),
        "inputs": {
            n: {
                "default": False,
                "at": {str(t): True for t, p in enumerate(long_run) if p[i]},
            }
            for i, n in enumerate(names)
        },
        "checks": [
            {"tick": t, "port": "pending", "equals": v} for t, v in enumerate(expected)
        ],
    }
    artifact = artifacts.build(robot.scalar_board(dict(dna, cases=[case]), body))
    result.update(artifact=artifact, replay=artifacts.verify(artifact))
    return result


def compare_indicator(artifact, obs, names):
    artifacts.verify(artifact)
    trace = obs["measurements"]["trace"]
    pulses = [[n == t["event"] for n in names] for t in trace]
    actual = run(artifact["payload"]["cases"][0]["program"], pulses)
    return {
        "pending": actual,
        "mismatches": sum(
            v != (t["backlog"] == "seeking help")
            for v, t in zip(actual, trace, strict=True)
        ),
        "bypass_mismatches": obs["measurements"]["mismatches"],
    }


def experiment(folder, variant, reader=None):
    folder.mkdir(exist_ok=False, parents=True)
    with needs.database(folder / "needs.sqlite3") as db:
        key = needs.remember(db, observation(variant), str(folder))
        return execute(db, key, folder, variant, reader)


def execute(db, key, folder, variant, reader=None):
    log = needs.history(db, key)
    obs = next(
        e["data"]["observation"] for e in reversed(log) if e["kind"] == "attempt"
    )
    if obs != observation(variant) or needs.get(db, key)["state"] in (
        "resolved",
        "dormant",
    ):
        raise ValueError("Requires an active, matching indicator measurement")
    model_hash = None
    if reader is None:
        try:
            model_hash = hive.model_hash()
        except OSError:
            # Let the normal reader record its failure in the development log.
            pass
    source = {
        "variant": variant,
        "need": key,
        "observation": obs,
        "model": hive.MODEL if reader is None else "scripted",
        "model_hash": model_hash,
        "suppliers": {
            "observer": "fixture",
            "primitives": "volumes.robot",
            "interpretation": "hive" if reader is None else "scripted",
            "wiring": "typed search",
            "runtime": "volumes.engine",
        },
    }
    hive.save(folder, "source", source)
    recorder = Recorder(folder, reader or hive.consult)
    result = develop(variant, recorder, lambda dna: hive.save(folder, "genome", dna))
    hive.save(folder, "result", result)
    return finish(db, key, folder, source, result, recorder.calls, log[-1]["seq"])


def help_request(result):
    rounds = result["rounds"]
    tried = [r["proposal"]["choice"]["part"] for r in rounds if "proposal" in r]
    last = rounds[-1]
    trouble = last.get("feedback") or result.get("qualification")
    reflection = next(
        (r["proposal"]["reflection"] for r in reversed(rounds) if "proposal" in r), {}
    )
    question = reflection.get(
        "question", "Can you help explain the unresolved discrepancy?"
    )
    return (
        question
        + f" Tried {tried} over {len(rounds)} rounds. "
        + json.dumps(trouble)[:450]
        + " Need: "
        + reflection.get("need", "an explanation of the indicator mismatch")
        + ". Check whether a candidate matches the backlog through silence and resolution."
    )


def finish(db, key, folder, source, result, calls, version):
    variant = source["variant"]
    obs = source["observation"]
    artifact = result.get("qualification", {}).get("artifact")
    record = {
        "folder": str(folder.resolve()),
        "source": source,
        "digest": artifacts.digest([source, calls, result]),
    }
    latest = next(
        (
            r["proposal"]["reflection"]
            for r in reversed(result["rounds"])
            if "proposal" in r
        ),
        {},
    )
    with db:
        db.execute("BEGIN IMMEDIATE")
        if needs.history(db, key)[-1]["seq"] != version:
            raise ValueError("Need changed during development")
        needs.event(db, key, "development", record)
        if artifact:
            # Load the retained copy and run it at the receiver before closing.
            needs.event(
                db,
                key,
                "capability",
                dict(artifact=artifact, genome=result["genome"], **record),
            )
            saved = needs.history(db, key)[-1]["data"]["artifact"]
            comparison = compare_indicator(saved, obs, VARIANTS[variant][0])
            if comparison["mismatches"] or not comparison["bypass_mismatches"]:
                raise ValueError("No verified improvement at receiver")
            record["installation"] = comparison
            needs.event(db, key, "installed", comparison)
            state = "resolved"
            question = ""
        else:
            state = "seeking help"
            question = help_request(result)
            record["request"] = question
        db.execute(
            """UPDATE needs SET state=?,need=?,question=?,test=?,evidence=? WHERE id=?""",
            (
                state,
                latest.get("need", "Indicator differs from backlog"),
                question,
                latest.get(
                    "test", "Replay the request through silence with zero mismatches"
                ),
                latest.get("evidence", "See development trace"),
                key,
            ),
        )
    record["state"] = state
    hive.save(folder, "receipt", record)
    return record


def verify(folder):
    source = artifacts.read(folder / "source.json")
    receipt = artifacts.read(folder / "receipt.json")
    variant = source["variant"]
    if variant not in VARIANTS or source["observation"] != observation(variant):
        raise ValueError("Unrecognized developmental observation")
    calls = []

    def replay(role, prompt, limit, **options):
        row = artifacts.read(folder / f"call-{len(calls) + 1}.json")
        if row.get("grammar") != options.get("grammar") or (role, prompt, limit) != (
            row["role"],
            row["prompt"],
            row["limit"],
        ):
            raise ValueError("Changed development prompt")
        calls.append(row)
        if "error" in row:
            raise ValueError(row["error"])
        return row["raw"]

    def frozen(dna):
        if dna != artifacts.read(folder / "genome.json"):
            raise ValueError("Changed frozen genome")

    result = develop(variant, replay, frozen)
    if (
        len(calls) != len(list(folder.glob("call-*.json")))
        or artifacts.digest(result)
        != artifacts.digest(artifacts.read(folder / "result.json"))
        or artifacts.digest([source, calls, result]) != receipt["digest"]
        or source != receipt["source"]
    ):
        raise ValueError("Changed development evidence")
    artifact = result.get("qualification", {}).get("artifact")
    if artifact:
        installed = compare_indicator(
            artifact, source["observation"], VARIANTS[variant][0]
        )
        if installed != receipt["installation"] or receipt["state"] != "resolved":
            raise ValueError("Changed installation")
    elif receipt["state"] != "seeking help" or receipt.get("request") != help_request(
        result
    ):
        raise ValueError("Unqualified development")
    if (folder / "genome.json").exists() != ("genome" in result):
        raise ValueError("Inconsistent frozen genome")
    return receipt


def arguments(actions):
    p = actions.add_parser(
        "experiment", help="run an isolated developmental experiment"
    )
    p.add_argument("experiment", choices=[OP])
    p.add_argument("--variant", choices=list(VARIANTS), default="original")
    p.add_argument("--out", type=Path, required=True)
    p = actions.add_parser("develop", help="develop an observed experimental need")
    p.add_argument("id", type=int)
    p.add_argument("--from", type=Path, dest="experiment_dir")
    p.add_argument("--out", type=Path, required=True)
    p = actions.add_parser("verify-development", help="replay without a model")
    p.add_argument("folder", type=Path)
    for name in ("capabilities", "indicator"):
        p = actions.add_parser(name)
        p.add_argument("--from", type=Path, dest="experiment_dir")
        if name == "indicator":
            p.add_argument("id", type=int)
            p.add_argument("events", nargs="+")


def command(opts):
    if opts.task == "experiment":
        record = experiment(opts.out, opts.variant)
    elif opts.task == "verify-development":
        record = verify(opts.folder)
    elif opts.task == "develop":
        path = (
            opts.experiment_dir / "needs.sqlite3"
            if opts.experiment_dir
            else needs.location()
        )
        if not path.is_file():
            raise ValueError("No local backlog at " + str(path))
        with needs.database(path) as db:
            row = needs.get(db, opts.id)
            if row["operation"] != OP:
                raise ValueError(
                    "No compatible developmental interface for this operation"
                )
            variant = next(
                (v for v in VARIANTS if observation(v)["goal"] == row["goal"]), None
            )
            if variant is None:
                raise ValueError("Unknown request interface")
            previous = next(
                (
                    e
                    for e in reversed(needs.history(db, opts.id))
                    if e["kind"] == "development"
                ),
                None,
            )
            if previous and previous["data"]["source"]["variant"] == "removed":
                variant = "restored"
            opts.out.mkdir(exist_ok=False, parents=True)
            record = execute(db, opts.id, opts.out, variant)
    else:
        path = (
            opts.experiment_dir / "needs.sqlite3"
            if opts.experiment_dir
            else needs.location()
        )
        if (
            not path.is_file()
            and opts.task == "capabilities"
            and not opts.experiment_dir
        ):
            print("No retained capabilities.")
            return 0
        if not path.is_file():
            raise ValueError("No local backlog at " + str(path))
        db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            shelf = {
                key: json.loads(data)
                for key, data in db.execute(
                    "SELECT id,data FROM events WHERE kind='capability' ORDER BY seq"
                )
            }
        finally:
            db.close()
        if opts.task == "capabilities":
            for key, entry in shelf.items():
                print(
                    key,
                    entry["source"]["model"],
                    entry["source"]["observation"]["goal"],
                    entry["folder"],
                )
            if not shelf:
                print("No retained capabilities.")
            return 0
        if opts.id not in shelf:
            raise ValueError("Unknown capability")
        item = shelf[opts.id]
        names = VARIANTS[item["source"]["variant"]][0]
        if set(opts.events) - set(names) - {"quiet", "both"}:
            raise ValueError("Expected " + ", ".join(names + ["quiet", "both"]))
        artifact = item["artifact"]
        artifacts.verify(artifact)
        history = [[event in ("both", name) for name in names] for event in opts.events]
        print(json.dumps(run(artifact["payload"]["cases"][0]["program"], history)))
        return 0
    print(json.dumps(record, indent=2))
    return int(opts.task != "verify-development" and record["state"] != "resolved")
