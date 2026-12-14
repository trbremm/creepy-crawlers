"""Run python -m colony_drift.replay, or add --save to refresh evidence.json."""
import argparse
import json
from pathlib import Path
import subprocess

from colony import consumer
from colony.second import node
from colony.study import port, report

HERE = Path(__file__).parent
COLONY = HERE.parent / "colony"


def experiment():
    fresh = json.loads((COLONY / "second.json").read_text())["fresh"]
    stale = node("graduation.cjs", fresh["retained"])["stale"]
    assert stale == fresh["stale"] and stale["next"]["index"] == -1
    scientist = json.loads((COLONY / "scientist.json").read_text())
    consumer.check(port(scientist["board"]))
    buy = node("price.cjs")["buy"]
    compiled = report(buy, lambda expensive, shared: not expensive or shared, "xy")
    assert compiled["correct"] == 4
    command = ["node", str(HERE / "twins.cjs")]
    result = json.loads(subprocess.check_output(
        command, input=json.dumps(dict(stale=stale, decisions=compiled["vector"])),
        text=True, timeout=15))
    # Independent accounting across equal weights, per menu. A fixed unconditional
    # purchase can choose the most informative legal row, including in the hidden menu.
    for menu, policies in result["totals"].items():
        for policy, record in policies.items():
            assert record["loss"] == 4 * record["errors"] + record["charge"]
            assert record["charge"] == 3 * record["calls"]
            if menu == "hidden":
                assert record["errors"] == 6
        if menu == "open":
            assert policies["exposure"]["loss"] == 20
            assert min(policies[p]["loss"] for p in ("wait", "always", "old", "young")) == 24
    return dict(stale=stale, priceGate=buy, compiled=compiled, **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    evidence = experiment()
    path = HERE / "evidence.json"
    if args.save:
        path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    elif json.loads(path.read_text(encoding="utf-8")) != evidence:
        raise SystemExit("replay differs from saved evidence")
    print(json.dumps(evidence["totals"], indent=2))
