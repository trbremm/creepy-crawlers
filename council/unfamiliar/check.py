"""Audit the design and archived baseline only. No creature decisions."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from pandora.retrofit import outcome_twins, teams


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(fronts, cases):
    expected = dict(inquiry=25, meaning=20, development=20, imagination=15, selfhood=10)
    require(len(fronts) == 5 and {r["id"]: r["percent"] for r in fronts} == expected,
            "changed investment")
    pairs = lambda rows: {(r["theory"], r["integration"]) for r in rows}
    require(pairs(fronts) == pairs(teams()), "uncovered pair")
    a, b = cases["changed"], cases["deceptive"]
    require(outcome_twins(a["events"], b["events"]), "visible history leak")
    require(a["after"] == b["after"], "different stored responses")
    different = sum(x["real"] != y["real"] for x, y in zip(a["events"], b["events"], strict=True))
    require(different > 0, "missing hidden contradiction")
    return dict(fronts=len(fronts), shared_percent=100-sum(expected.values()),
                matched_steps=len(a["events"]), divergent_grades=different)


if __name__ == "__main__":
    fronts = json.loads((HERE / "fronts.json").read_bytes())
    cases = json.loads((ROOT / "ouroboros/seebug-truth/witness.json").read_bytes())["learn"]["cases"]
    print(json.dumps(audit(fronts, cases)))
    # A revealed feedback bit must break the match.
    event = cases["deceptive"]["events"][0]
    event["feedback"] = 1 - event["feedback"]
    try:
        audit(fronts, cases)
    except ValueError as exc:
        if str(exc) != "visible history leak":
            raise
    else:
        raise RuntimeError("leak went undetected")
