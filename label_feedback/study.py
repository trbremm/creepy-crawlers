"""Run python -S -m label_feedback.study. Only judge sees the ledger."""
from itertools import product
import json
from pathlib import Path

from babel_listener.listen import FILE, compile_block, grow

LISTEN, COST = grow()
RECOVER, EXTRA = compile_block(
    dict(inputs=["action", "miss"], cells={"door": ["parity", "action", "miss"]},
         outputs=["door"]), json.loads(FILE.read_text())["gates"])
SENDERS = ((1, 0), (1, 1))
MODES = ("erased", "paid", "first", "swapped", "miss", "label", "restored")


def expose(mode, t, buy, action, door):
    if mode == "label" or (mode in ("paid", "first") and (buy or (mode == "first" and t == 0))):
        return "label", door
    if mode in ("miss", "swapped", "restored"):
        return "miss", int(door != action) ^ int(mode == "swapped")
    return "absent", None


def update(history, action, kind, value):
    if kind == "absent":
        return history
    bit = RECOVER((action, value))[0] if kind == "miss" else value
    return history[1:] + (bit,)


def run(mode, history, schedule):
    trace = []
    for t, (sender, door) in enumerate(schedule):
        events = []

        def send(key):
            events.append(key)
            return sender[1 if key == "ask" else door]

        buy, action = LISTEN(history, lambda: send("ask"), lambda: send("pulse"))
        assert events == ["ask"] * buy + ["pulse"]
        kind, bit = expose(mode, t, buy, action, door)
        after = update(history, action, kind, bit)
        trace.append(dict(history=history, buy=buy, reply=sender[1] if buy else None,
                          pulse=sender[door], action=action, door=door, signal=kind,
                          value=bit, after=after, loss=buy + 20 * (action != door)))
        history = after
    return trace


def tally(trace):
    return dict(pulses=len(trace), paid_replies=sum(r["buy"] for r in trace),
                label_bits=sum(r["signal"] == "label" for r in trace),
                miss_bits=sum(r["signal"] == "miss" for r in trace),
                misses=sum(r["action"] != r["door"] for r in trace),
                loss=sum(r["loss"] for r in trace))


def study():
    start = (0, 0, 0, 1, 1)
    pair = ((SENDERS[1], 1),) * 2
    assert tally(run("erased", start, pair))["loss"] == 40
    witness = {m: run(m, start, pair) for m in MODES}
    for mode, trace in witness.items():
        rescued = mode in ("first", "miss", "label", "restored")
        assert [r["buy"] for r in trace] == [0, int(rescued)]
        assert tally(trace)["loss"] == (21 if rescued else 40)
    deep = {m: run(m, (0,)*5, pair * 2) for m in ("first", "paid", "miss")}
    assert [r["buy"] for r in deep["first"]] == [0]*4
    assert [r["buy"] for r in deep["miss"]] == [0, 0, 0, 1]

    totals = {m: [] for m in MODES}
    locked, changed, escaped = set(), 0, 0
    swapped = dict(buy=0, action=0, better=0, worse=0)
    for history in product((0, 1), repeat=5):
        for schedule in product(product(SENDERS, (0, 1)), repeat=2):
            trials = {m: run(m, history, schedule) for m in MODES}
            for m, trace in trials.items():
                totals[m].extend(trace)
            assert trials["miss"] == trials["restored"]
            for a, b in zip(trials["miss"], trials["label"]):
                assert a["after"] == b["after"] and a["action"] == b["action"]
                assert a["buy"] == b["buy"]
            actual, crossed = trials["miss"][1], trials["swapped"][1]
            for k in ("buy", "action"):
                swapped[k] += int(actual[k] != crossed[k])
            swapped["better"] += actual["loss"] < crossed["loss"]
            swapped["worse"] += actual["loss"] > crossed["loss"]
            first, second = trials["paid"]
            if not first["buy"]:
                locked.add(history)
                assert first["after"] == second["after"] == history and not second["buy"]
                escaped += trials["first"][1]["buy"]
            else:
                changed += 1 - second["buy"]
    assert len(locked) == 17 and escaped and changed
    assert swapped == dict(buy=224, action=112, better=116, worse=116)
    assert tally(totals["miss"]) == tally(totals["swapped"])
    return dict(second_turn_differences=swapped, steps=[*COST, EXTRA], locked=len(locked), free_first_unlocks=escaped,
                paid_to_wait=changed, totals={m: tally(v) for m, v in totals.items()},
                witness=witness, deep=deep)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    evidence = json.dumps(study(), indent=2)
    where = Path(__file__).with_name("results.json")
    if where.exists():
        assert json.loads(where.read_text()) == json.loads(evidence)
    print(evidence)
