"""Backward chaining over trusted local operations. No experiment code as input."""
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Supplier:
    name: str
    source: str
    output: str
    inputs: tuple
    apply: object


def compose(want, suppliers, trail=()):
    """Yield dependency-first DAGs, sharing exactly one producer per port."""
    if want in trail or len(trail) >= 24:
        return
    for op in suppliers:
        if op.output != want:
            continue
        pools = []
        for port in op.inputs:
            choices = list(compose(port, suppliers, trail + (want,)))
            if not choices:
                break
            pools.append(choices)
        else:
            for branches in product(*pools):
                plan = {}
                for branch in branches:
                    if any(k in plan and plan[k] != v for k, v in branch.items()):
                        break
                    plan.update(branch)
                else:
                    yield {**plan, want: op}


def execute(plan, **context):
    results = {}
    for port, op in plan.items():
        results[port] = op.apply(context, *(results[key] for key in op.inputs))
    return results


def worker(script, data, *args):
    raw = subprocess.check_output(["node", script, *args], cwd=ROOT, timeout=60,
                                  input=json.dumps(data, allow_nan=False).encode())
    return json.loads(raw)


def investigate(predictions, truth):
    if not predictions:
        return dict(status="missing", candidates=[], examples=[])
    if any(set(row) != set(truth) for row in predictions.values()):
        raise ValueError("Incomplete observation")
    result = worker("insight/investigate.cjs", dict(predictions=predictions, truth=truth))
    if result["status"] == "resolved":
        winner, = result["candidates"]
        # The hive stops at a singleton. Check even the probes it never asked for.
        if predictions[winner] != truth:
            result.update(status="conflict", candidates=[])
    return result
