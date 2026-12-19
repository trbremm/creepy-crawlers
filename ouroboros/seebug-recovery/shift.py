"""Bounded replay for #845. Run python -B -m ouroboros.seebug-recovery.shift."""
import json
from pathlib import Path
from pandora import seebug_recovery as r

HERE = Path(__file__).parent


def run():
    reference = json.loads((HERE / "comparison.json").read_bytes())
    rows = list(r.practice(4911, 2048))
    exams = {str(n): r.challenge(84519, n) for n in (21, 33)}
    gauge = reference["gauge"]

    def score(state):
        return {depth: r.grade(state, streams) for depth, streams in exams.items()}

    result = {"frozen": {"fresh": reference["starts"]["weak"], "shift": score(r.old(11))}}
    assert result["frozen"]["fresh"] == r.grade(r.old(11), r.challenge(32502, 21))
    mask = None
    for arm in ("adaptive", "rotate", "severed", "schedule", "latched"):
        _, _, data, state, gates = r.fork(("weak", gauge, 11, rows, None, arm,
                                         mask if arm == "rotate" else None))
        assert data == reference["cases"]["weak"][arm], (arm, data)
        if arm == "adaptive":
            assert state == json.loads((HERE / "weak.json").read_bytes())
            mask = r.rotate(rows, gates)
            assert sum(mask) == sum(gates) == 7
        if arm == "rotate":
            assert gates == mask
        result[arm] = dict(fresh=data["fresh"], caps=data["capped"], shift=score(state))
        print(arm, result[arm], flush=True)
    return result


if __name__ == "__main__":
    scores = run()
    path = HERE / "shift.json"
    if path.exists():
        assert scores == json.loads(path.read_bytes())
    else:
        path.write_text(json.dumps(scores, indent=2) + "\n", encoding="utf-8")
