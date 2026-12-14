"""Date a command-dependent light forecast at saved nursery transitions."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from nursery import life, store
from nursery_reader.__main__ import SOURCE, DRIVER, read, sign, forecast


def probe(s, port, intervention):
    state = deepcopy(s)
    memory = state["memory"] if port == "prediction" else state["shadow"]["memory"]
    if intervention == "cold":
        for cell in memory.values():
            cell[1] = 0.
    if intervention == "swap":
        memory["-1"][1], memory["1"][1] = memory["1"][1], memory["-1"][1]
    result = []
    for prior in (-1, 1):
        for command in (-1, 1):
            fork = deepcopy(state)
            fork["prior"] = prior
            frame = life.tick(fork, {"request": command})
            assert frame["accepted"] == command and frame["prior"] == prior
            result.append(frame[port])
    return result


def observe(script, s, port, intervention):
    values = probe(s, port, intervention)
    events = [dict(word=word, t=2, x=int(word[1]), y=int(value > 5))
              for word, value in zip(("00", "01", "10", "11"), values)]
    rule, = read(script, events)["rules"]
    return dict(lux=[round(v, 3) for v in values], rule=rule)


def run(root):
    script = root/"mind.mjs"
    script.write_bytes(subprocess.check_output(["git", "show", SOURCE]) + DRIVER)
    home = root/"home"
    store.create(home, rng=17)
    trace, controls, fresh = [], [], []

    def step(cmd, **opt):
        row = store.step(home, cmd, opt)
        if isinstance(row, dict):
            return {k: row[k] for k in ("age", "accepted", "delta", "prediction", "trial")}

    def inspect():
        with store.session(home) as (db, s):
            seq, kind = db.execute("SELECT seq,kind FROM journal ORDER BY seq DESC LIMIT 1").fetchone()
        record = dict(seq=seq, kind=kind, age=s["age"], prior=s["prior"])
        for port in (["prediction", "trial"] if s["shadow"] else ["prediction"]):
            if (kind, port) in (("shadow", "trial"), ("activate", "prediction")):
                cold = observe(script, s, port, "cold")
                assert cold["rule"] == "0000"
                controls.append(dict(seq=seq, port=port, cold=cold,
                                     swap=observe(script, s, port, "swap")))
            record[port] = observe(script, s, port, "intact")
        trace.append(record)

    inspect()
    step("tick", passive=True)
    inspect()
    for block, change in [("00110011", "shadow"), ("10100110", "activate")]:
        for bit in block:
            last = step("tick", request=2*int(bit)-1)
            inspect()
        step(change)
        inspect()

    frozen = trace[-1]["prediction"]["rule"]
    for bit in "01101001":
        frame = step("tick", request=2*int(bit)-1)
        guess = forecast(frozen, last, frame)
        fresh.append(dict(age=frame["age"], pair=sign(last["accepted"])+sign(frame["accepted"]),
                          guess=guess, active=round(frame["prediction"], 3),
                          delta=round(frame["delta"], 3), actual=int(frame["delta"] > 5)))
        last = frame

    first = {p: next((r["seq"] for r in trace if p in r and
                      r[p]["rule"][::2] != r[p]["rule"][1::2]), None)
             for p in ("prediction", "trial")}
    return dict(first=first, controls=controls, trace=trace, fresh=fresh)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        print(json.dumps(run(Path(tmp)), indent=2))
