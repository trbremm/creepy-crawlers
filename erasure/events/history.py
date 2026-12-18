"""Replay the three historical river layouts, keeping their reference arms."""
import contextlib
import io
import json
from pathlib import Path
import tempfile

from mendel.event_contact import grow
from ouroboros.river import study
from .school import HERE


def replay():
    record = json.loads((HERE / "results.json").read_bytes())[0]
    sheet = grow(record["genome"])
    output = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(output):
        study(Path(tmp), "order.mjs", sheet=sheet)
    reference = (HERE.parents[1] / "ouroboros/order.jsonl").read_text().splitlines()
    actual = output.getvalue().splitlines()
    assert len(reference) == len(actual) == 3
    summary = []
    for line, old in zip(actual, reference):
        row = json.loads(line)
        for bridge, report in row["results"].items():
            for twin, exam in enumerate(report["request"]):
                for span, arms in exam.items():
                    result = arms.pop("selected")
                    summary.append(dict(seed=row["seed"], bridge=bridge, twin=twin,
                                        span=span, **result))
        assert row == json.loads(old), "Historical control changed"
    return summary


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
