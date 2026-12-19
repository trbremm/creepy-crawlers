"""Issue 838. Matched healthy replay of the archived four-outcome law."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import sys

from .seebug_learned import pupil, calibrate, worker, practice, targets, challenge, grade

LAB = Path(__file__).resolve().parents[1] / "ouroboros/seebug-learned"


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def exam(state):
    return dict(prior=grade(state, challenge(32502, 21)),
                unseen=grade(state, challenge(33278, 27)))


def play(state, rows, offset=0):
    trace = []
    with worker(state) as c:
        for i, (stream, cue) in enumerate(rows, offset):
            reply = c(practice=stream, cue=cue)
            reward = int(reply == targets(stream, cue, True)[0])
            event = c(bit=reward)
            row = dict(question=i+1, cue=cue, reply=reply, reward=reward, event=event)
            if i < 96:
                row["random"] = c(save=True)["randomState"]
            trace.append(row)
        return c(save=True), trace


def compare(rows, left, right):
    result = {}
    for i, (a, b) in enumerate(zip(left, right, strict=True)):
        for field in ("active", "after", "reply", "reward", "random"):
            if field in result:
                continue
            x, y = (r["event"] if field in ("active", "after") else r for r in (a, b))
            if x.get(field) != y.get(field):
                result[field] = dict(stream=rows[i][0], left=a, right=b)
    return result


def run(out):
    law = json.loads((LAB/"school.json").read_bytes())["law"]
    reference = json.loads((LAB/"comparison.json").read_bytes())["healthy"]
    rows = list(practice(32504, 2048))
    initial = pupil(29, law, "learned")
    result = dict(law=law, initial=digest(initial), inputs=digest(rows),
                  frozen=exam(initial), arms={}, differences={})
    prefix, history = play(initial, rows[:24])
    assert [r["question"] for r in history if r["event"]["active"]] == [24]
    result.update(fork=digest(prefix), first=history[-1], frozenAfterFirst=exam(prefix))
    traces = {}
    for arm in ("learned", "once", "blank", "exchange", "fixed"):
        if arm in ("learned", "once"):
            fork = deepcopy(prefix)
            if arm == "once":
                fork["law"]["gain"] = [0]*len(law["gain"])
            end, tail = play(fork, rows[24:], 24)
            trace = history + tail
        else:
            start = pupil(29, calibrate() if arm=="fixed" else law, arm)
            assert all(start[k] == initial[k] for k in ("reader","tiles","randomState"))
            end, trace = play(start, rows)
        traces[arm] = trace
        panel = dict(**exam(end), caps=sum(r["event"]["active"] for r in trace),
                     rewards=sum(r["reward"] for r in trace),
                     next24=sum(r["reward"] for r in trace[24:48]), end=digest(end))
        result["arms"][arm] = panel
        if arm != "learned":
            result["differences"][arm] = compare(rows, traces["learned"], trace)
        else:
            result["matchesArchivedState"] = end == json.loads((LAB/"healthy.json").read_bytes())
        out.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf8")
        print(arm, panel, flush=True)
    assert result["matchesArchivedState"]
    for arm, expected in reference.items():
        for key in ("prior", "unseen", "caps", "rewards"):
            assert result["arms"][arm][key] == expected[key], (arm, key)
    assert result["arms"]["once"]["caps"] == 1


if __name__ == "__main__":
    path = Path(sys.argv[1])
    path.touch(exist_ok=False)
    run(path)
