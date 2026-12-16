"""Fit lines and quadratics with product traces and local residual updates."""

import argparse
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from emit_js import emit
from engine import Compiler, Runner, encoded

HERE = Path(__file__).resolve().parent
SEEDS = (11, 29, 47)
BLOCK = tuple(Fraction(i, 4) for i in (-4, -3, -2, -1, 1, 2, 3, 4))
QUERIES = tuple(Fraction(i, 8) for i in (-7, -3, 0, 3, 7))
SETTLE = 96
TOLERANCE = 0.0001


def value(x):
    return {"value": x}


def previous(source):
    return {"from": source, "delay": 1}


def output(source):
    return {"type": "scalar", "source": source}


def op(operation, *inputs):
    return {"op": operation, "inputs": list(inputs)}


def add_terms(nodes, prefix, terms):
    total = terms[0]
    for i, term in enumerate(terms[1:], 1):
        key = f"{prefix}_{i}"
        nodes[key] = op("add", total, term)
        total = f"{key}.out"
    return total


def descriptor(degree, square):
    """Repeat one product trace per distinct moment and one residual row per coefficient."""
    moment = {
        "inputs": {"a": "scalar", "b": "scalar", "sample": "flag"},
        "parameters": {"retain": 1, "gain": "1/64"},
        "nodes": {
            "product": op("mul", "@a", "@b"),
            "ingress": op("mul", "product.out", value({"param": "gain"})),
            "retained": op("mul", previous("trace.out"), value({"param": "retain"})),
            "updated": op("add", "ingress.out", "retained.out"),
            "trace": op("select", "@sample", "updated.out", previous("trace.out")),
        },
        "outputs": {"out": output("trace.out")},
    }
    inputs = {"x": "scalar", "y": "scalar", "sample": "flag", "solve": "flag"}
    nodes = {}
    basis = [value(1), "@x"]
    if degree == 2:
        if square == "internal":
            nodes["square"] = op("mul", "@x", "@x")
            square_port = "square.out"
        else:
            inputs["square"] = "scalar"
            square_port = "@square"
        nodes["centered"] = op("add", square_port, value("-15/32"))
        nodes["quadratic"] = op("mul", "centered.out", value(2))
        basis.append("quadratic.out")

    def add_moment(name, a, b):
        nodes[name] = {
            "use": "moment",
            "inputs": {"a": a, "b": b, "sample": "@sample"},
            "parameters": {key: {"param": key} for key in ("retain", "gain")},
        }

    for i, a in enumerate(basis):
        add_moment(f"target_{i}", a, "@y")
        for j in range(i, len(basis)):
            add_moment(f"gram_{i}_{j}", a, basis[j])

    predictions = []
    for i, feature in enumerate(basis):
        terms = []
        for j in range(len(basis)):
            key = f"opposition_{i}_{j}"
            lo, hi = sorted((i, j))
            nodes[key] = op("mul", f"gram_{lo}_{hi}.out", previous(f"coefficient_{j}.out"))
            terms.append(f"{key}.out")
        opposition = add_terms(nodes, f"row_{i}", terms)
        nodes[f"negative_{i}"] = op("half", opposition)
        nodes[f"residual_{i}"] = op("add", f"target_{i}.out", f"negative_{i}.out")
        nodes[f"step_{i}"] = op("mul", f"residual_{i}.out", value("1/2"))
        old = previous(f"coefficient_{i}.out")
        nodes[f"update_{i}"] = op("add", old, f"step_{i}.out")
        nodes[f"hold_{i}"] = op("select", "@solve", f"update_{i}.out", old)
        nodes[f"coefficient_{i}"] = op("select", "@sample", value(0), f"hold_{i}.out")
        nodes[f"prediction_{i}"] = op("mul", feature, f"coefficient_{i}.out")
        predictions.append(f"prediction_{i}.out")
    prediction = add_terms(nodes, "prediction_sum", predictions)
    outputs = {"prediction": output(prediction)}
    outputs.update({f"coefficient_{i}": output(f"coefficient_{i}.out") for i in range(len(basis))})
    fit = {"inputs": inputs, "parameters": moment["parameters"], "nodes": nodes, "outputs": outputs}
    return {"version": 1, "entry": "fit", "modules": {"moment": moment, "fit": fit}, "cases": []}


def truth(x, coefficients):
    return sum(c * x**i for i, c in enumerate(coefficients))


def fixtures(rng, degree):
    initial = [Fraction(rng.randint(-8, 8), 8) for _ in range(degree + 1)]
    if not initial[-1]:
        initial[-1] = Fraction(1, 8)
    changed = initial.copy()
    direction = rng.choice((-1, 1))
    changed[1] += direction
    if degree == 2:
        changed[2] -= Fraction(direction, 2)

    clean, stationary, switched = [], [], []
    for count in range(0, 64, len(BLOCK)):
        for x in rng.sample(BLOCK, len(BLOCK)):
            noise = Fraction(rng.randint(-64, 64), 1024)
            y = truth(x, initial)
            if count < 32:
                clean.append((x, y))
            stationary.append((x, y + noise))
            switched.append((x, (y if count < 32 else truth(x, changed)) + noise))
    return [
        ("clean", clean, initial, initial),
        ("reversed", clean[::-1], initial, initial),
        ("stationary", stationary, initial, initial),
        ("switch", switched, initial, changed),
    ]


def oracle(samples, degree, retain):
    x, y = np.array(samples, dtype=float).T
    weights = np.sqrt(retain ** np.arange(len(x) - 1, -1, -1))
    features = np.polynomial.polynomial.polyvander(x, degree)
    coefficients, _, rank, _ = np.linalg.lstsq(features * weights[:, None], y * weights, rcond=None)
    if rank != degree + 1:
        raise ValueError(f"Unexpected reference rank {rank}")
    return np.polynomial.polynomial.polyval(np.array(QUERIES, dtype=float), coefficients).tolist()


def rmse(a, b):
    return float(np.sqrt(np.mean(np.square(np.subtract(a, b)))))


def run_case(program, samples, initial, changed, degree, retain):
    runner = Runner.from_program(program)
    timeline, checkpoints, checks, exact_predictions = [], [], [], []

    def step(x=Fraction(0), y=Fraction(0), sample=False, solve=False):
        signals = {"x": x, "y": y, "sample": sample, "solve": solve, "square": x * x}
        row = [(slot, signals[key]) for key, (slot, _) in program["inputs"].items()]
        timeline.append([(slot, encoded(signal)) for slot, signal in row])
        return runner.step(row, encode_output=False)

    for count, (x, y) in enumerate(samples, 1):
        step(x, y, sample=True)
        if count < 32 or count % 8:
            continue
        for _ in range(SETTLE):
            step(solve=True)
        predicted = []
        for query in QUERIES:
            prediction, *coefficients = step(query)
            exact_predictions.append(prediction)
            predicted.append(float(prediction))
            checks.append([len(timeline) - 1, predicted[-1]])
        reference = oracle(samples[:count], degree, retain)
        expected = [float(truth(query, initial if count <= 32 else changed)) for query in QUERIES]
        checkpoints.append({
            "samples": count,
            "coefficients": list(map(float, coefficients)),
            "prediction": predicted,
            "oracle": reference,
            "truth": expected,
            "oracle_max_error": max(abs(p - r) for p, r in zip(predicted, reference)),
            "truth_rmse": rmse(predicted, expected),
        })
    return checkpoints, {"timeline": timeline, "checks": checks}, exact_predictions


def verify_js(programs, cases):
    script = """
import {readFileSync} from 'node:fs';
import {prepare, run} from './engine.mjs';
import {pathToFileURL} from 'node:url';
const {runners} = await import(pathToFileURL(process.argv[1]));
const {programs, cases} = JSON.parse(readFileSync(0, 'utf8'));
const errors = {interpreted: 0, specialized: 0};
let queries = 0;
for (const {program_id, timeline, checks} of cases) {
    const input = prepare(programs[program_id], timeline);
    const traces = {
        interpreted: run(input),
        specialized: runners[program_id](input.timeline)
    };
    for (const [tick, expected] of checks) {
        for (const [backend, trace] of Object.entries(traces)) {
            const error = Math.abs(trace[tick][0] - expected);
            if (!Number.isFinite(error)) throw new Error(backend + ' produced a non-finite output');
            errors[backend] = Math.max(errors[backend], error);
        }
        queries++;
    }
}
console.log(JSON.stringify({queries, errors}));
"""
    with TemporaryDirectory() as temp:
        compiled = Path(temp) / "curve_fit.mjs"
        compiled.write_text(emit({"runs": [{"program": p} for p in programs]}), encoding="utf-8")
        result = subprocess.run(
            ["node", "--input-type=module", "-e", script, str(compiled)], cwd=HERE,
            input=json.dumps({"programs": programs, "cases": cases}), text=True,
            capture_output=True, check=True,
        )
    return json.loads(result.stdout)


def summarize(rows, exact):
    indexed = {
        (r["degree"], r["seed"], r["draw"], r["fixture"], r["square"], r["fading"]): r
        for r in rows
    }
    orders = [
        exact[key] == exact[(*key[:3], "reversed", *key[4:])]
        for key in exact if key[3] == "clean" and not key[5]
    ]
    squares = [
        exact[key] == exact[(*key[:4], "internal", key[5])]
        for key in exact if key[4] == "supplied"
    ]
    summary = {
        "streams": len(rows),
        "checkpoints": sum(len(r["checkpoints"]) for r in rows),
        "fit_pass_streams": sum(all(c["oracle_max_error"] <= TOLERANCE for c in r["checkpoints"]) for r in rows),
        "max_oracle_error": max(c["oracle_max_error"] for r in rows for c in r["checkpoints"]),
        "exact_order": [sum(orders), len(orders)],
        "exact_square": [sum(squares), len(squares)],
        "fading": {},
    }
    for degree, square in [(1, "line"), (2, "internal")]:
        summaries = {}
        for fixture in ("stationary", "switch"):
            pairs = [
                (r, indexed[(*key[:5], True)]) for key, r in indexed.items()
                if key[0] == degree and key[3:6] == (fixture, square, False)
            ]
            checkpoints = [
                {
                    "samples": fixed["samples"],
                    "fixed_mean_rmse": float(np.mean([a["checkpoints"][i]["truth_rmse"] for a, _ in pairs])),
                    "fading_mean_rmse": float(np.mean([b["checkpoints"][i]["truth_rmse"] for _, b in pairs])),
                    "fading_wins": sum(b["checkpoints"][i]["truth_rmse"] < a["checkpoints"][i]["truth_rmse"]
                                       for a, b in pairs),
                    "cases": len(pairs),
                }
                for i, fixed in enumerate(pairs[0][0]["checkpoints"])
            ]
            summaries[fixture] = checkpoints
        summary["fading"][degree] = summaries
    return summary


def write_replay(result_path):
    rows = json.loads(result_path.read_text(encoding="utf-8"))["streams"]
    cases = {}
    for row in rows:
        if (row["seed"], row["draw"]) != (SEEDS[0], 0) or row["square"] == "supplied":
            continue
        if row["fixture"] not in ("stationary", "switch"):
            continue
        key = f'{row["degree"]}:{row["fixture"]}'
        case = cases.setdefault(key, {
            "samples": [[float(Fraction(v)) for v in sample] for sample in row["samples"]],
            "initial": [float(Fraction(v)) for v in row["initial"]],
            "changed": [float(Fraction(v)) for v in row["changed"]],
        })
        case["fading" if row["fading"] else "fixed"] = [
            {"coefficients": point["coefficients"], "rmse": point["truth_rmse"]}
            for point in row["checkpoints"]
        ]
    path = HERE.parent / "docs" / "method" / "curve-fit.json"
    path.write_text(json.dumps(cases, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-from", type=Path, help="Export the site replay from a saved result")
    args = parser.parse_args()
    if args.replay_from:
        write_replay(args.replay_from)
        return
    variants = [(1, "line"), (2, "supplied"), (2, "internal")]
    arms = [(degree, square, fading) for degree, square in variants for fading in (False, True)]
    programs = [
        Compiler(descriptor(degree, square)).build({"retain": "7/8", "gain": "1/8"} if fading else {})
        for degree, square, fading in arms
    ]
    rows, replay, exact = [], [], {}
    for degree in (1, 2):
        for seed in SEEDS:
            rng = random.Random(seed)
            for draw in range(3):
                for fixture, samples, initial, changed in fixtures(rng, degree):
                    for program_id, arm in enumerate(arms):
                        arm_degree, square, fading = arm
                        if arm_degree != degree or (fixture == "reversed" and fading):
                            continue
                        points, trace, predictions = run_case(
                            programs[program_id], samples, initial, changed, degree, 7/8 if fading else 1,
                        )
                        exact[(degree, seed, draw, fixture, square, fading)] = predictions
                        replay.append({"program_id": program_id, **trace})
                        rows.append(dict(degree=degree, seed=seed, draw=draw, fixture=fixture, square=square,
                                         fading=fading, initial=list(map(str, initial)), changed=list(map(str, changed)),
                                         samples=[list(map(str, xy)) for xy in samples], checkpoints=points))
    summary = summarize(rows, exact)
    summary["javascript"] = verify_js(programs, replay)
    result = {
        "settle_ticks": SETTLE, "queries": list(map(str, QUERIES)),
        "summary": summary, "streams": rows,
    }
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = HERE / "results" / f"curve_fit_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(result, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination.relative_to(HERE.parent))
    print(json.dumps({key: value for key, value in summary.items() if key != "fading"}, indent=2))
    for degree, fixtures_ in summary["fading"].items():
        for fixture, checkpoints in fixtures_.items():
            print(f"degree {degree} {fixture}: {checkpoints[-1]}")


if __name__ == "__main__":
    main()
