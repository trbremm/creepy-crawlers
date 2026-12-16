"""Compile a local hive's conditional decisions. No authored action defaults."""

import json

from volumes import engine, genome


def schema():
    def options(items):
        return " | ".join(json.dumps(str(i)) for i in items)

    return (
        'root ::= index " " ms " " prediction'
        + "\nindex ::= "
        + options(range(31))
        + "\nms ::= "
        + options((100, 200, 300))
        + "\nprediction ::= "
        + options(("same", "different", "uncertain"))
    )


def develop(ask, goal, intent, table, signals, gene):
    # Independent contexts prevent the previous branch's tokens from priming the next.
    policy = {}
    conditions = {
        "initial": "No experience yet.",
        "missing": "The position reader is unavailable.",
        "false": "Still at the starting position. Goal unmet.",
        "true": "Settled at a new position. Goal achieved.",
    }
    for key, condition in conditions.items():
        history = [] if key == "initial" else [dict(row) for row in signals[-6:]]
        if history:
            history[-1]["result"] = {"true": True, "false": False, "missing": None}[key]
        data = dict(
            owner=goal,
            intention=intent,
            experiments=history,
            last_outcome=condition,
            activation_to_motor_units=[r["units"] for r in table],
        )
        if key not in ("initial", "missing"):
            data["reader"] = gene
        raw = ask(
            "You control one experiment in a rolling robot twin. Choose the most informative "
            "next action for this condition. Conserve effort when possible. Return activation index "
            "0..30 (0 waits), duration in ms and prediction of final position relative to start. "
            "Only a proposal. No physical movement.",
            json.dumps(data),
            32,
            grammar=schema(),
        )
        index, ms, prediction = raw.split()
        i, duration = int(index), int(ms)
        if (
            i not in range(31)
            or duration not in (100, 200, 300)
            or prediction not in LABELS
        ):
            raise ValueError("Invalid hive gene")
        policy[key] = dict(activation=i, duration_ms=duration, prediction=prediction)
    return policy


LABELS = ("same", "different", "uncertain")


def compile_policy(policy):
    nodes, outputs = {}, {}
    for k in ("activation", "duration_ms", "prediction"):

        def literal(state, k=k):
            v = policy[state][k]
            return {"value": LABELS.index(v) if k == "prediction" else v}

        nodes[k + "a"] = genome.node(
            "select", "@signal", literal("true"), literal("false")
        )
        nodes[k + "b"] = genome.node(
            "select", "@available", k + "a.out", literal("missing")
        )
        nodes[k] = genome.node("select", "@seen", k + "b.out", literal("initial"))
        outputs[k] = dict(type="scalar", source=k + ".out")
    module = dict(
        inputs=dict(seen="flag", available="flag", signal="flag"),
        nodes=nodes,
        outputs=outputs,
    )
    return engine.Compiler(
        dict(version=1, entry="policy", modules={"policy": module}, cases=[])
    ).build(prune_dead=True)


def decide(program, table, history):
    signal = history[-1]["result"] if history else None
    senses = dict(seen=bool(history), available=signal is not None, signal=bool(signal))
    runner = engine.Runner.from_program(program)
    values = runner.step(
        [(slot, senses[k]) for k, (slot, _) in program["inputs"].items()]
    )
    out = dict(zip(program["outputs"], map(int, values), strict=True))
    out["prediction"] = LABELS[out["prediction"]]
    out["units"] = table[out["activation"]]["units"]
    return out


def fit(ask, first, schema_text, readout, lessons):
    """Offer the hive its own counterexamples. Keep all failed genes."""
    rounds = []
    dna = first
    for attempt in range(3):
        errors = []
        for frames, label in lessons:
            answer = readout(dna, frames)[-1]
            if answer != label:
                errors.append(
                    dict(
                        expected=label,
                        observed=answer,
                        last_samples=[
                            {
                                k: round(f[k], 3)
                                for k in ("radius_mm", "pitch_degrees", "speed_mm_s")
                            }
                            for f in frames[-4:]
                        ],
                    )
                )
        rounds.append(dict(gene=dna, errors=errors))
        if not errors or attempt == 2:
            break
        raw = ask(
            "Repair your sensor gene. A stopped body can finish near or far from its start. "
            "Use a feature and threshold that separate the examples. The output is true when "
            "the feature is at least the threshold on the required number of recent samples. "
            "Return sensor, integer threshold, window length, required count. "
            "The counterexample is a training fixture, not a physical result.",
            json.dumps(
                dict(
                    previous=rounds,
                    examples=[
                        dict(
                            wanted=y,
                            last={
                                k: round(x[-1][k], 3)
                                for k in ("radius_mm", "pitch_degrees", "speed_mm_s")
                            },
                        )
                        for x, y in lessons
                    ],
                )
            ),
            36,
            grammar=schema_text,
        )
        feature, *params = raw.split()
        dna = [feature, *map(int, params)]
    return dna, rounds
