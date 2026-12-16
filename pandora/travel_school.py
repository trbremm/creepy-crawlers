"""Training and independent tests for a delayed sensory consequence."""
from statistics import mean
import json
import subprocess
from pathlib import Path

import numpy as np
from volumes.portable import FieldRunner
from mendel import travel

ROOT = Path(__file__).resolve().parents[1]


def cases():
    return json.loads(subprocess.check_output(["node", "pandora/travel_cases.mjs"], cwd=ROOT))


def checkpoint(brain):
    return json.loads(json.dumps(dict(tick=brain.tick, states=brain.states, history=brain.history)))


def restore(brain, saved):
    brain.tick = saved["tick"]
    brain.states = {int(k): list(v) for k, v in saved["states"].items()}
    brain.history = [[tuple(x) if x is not None else None for x in row] for row in saved["history"]]


def excite(brain, packets, mode="normal", saved=None):
    if saved is None:
        brain.reset()
    else:
        restore(brain, saved)
    recall = brain.program["outputs"]["recall"][0]
    experience = brain.program["outputs"]["experience"][0]
    for i, packet in enumerate(packets):
        if saved is not None and mode == "resume" and i < 20:
            continue
        if i == 20:
            if mode == "save":
                return checkpoint(brain)
            if mode == "reset":
                brain.reset()
            if mode in ("cut", "restore"):
                prior = checkpoint(brain)
                # Interrupt only the delayed join, leaving the current field intact.
                for row in brain.history:
                    row[experience] = (0., 0.)
                if mode == "restore":
                    restore(brain, prior)
        query = packet["query"]
        if mode == "swap":
            query = query[::-1]
        delivered = packet["delivered"]
        if mode == "shuffled":
            delivered = packets[(i+10)%20]["delivered"] if i < 20 else delivered
        brain.step(dict(increment=[x*30 for x in packet["increment"]],
                        delivered=[x*.3 for x in delivered], query=[x*.3 for x in query]))
    # A frozen linear readout of non-input neurons only. No raw sensor bypass.
    return [brain.states[recall][j] for j in brain.cells] + [1.]


def predict(features, weights):
    return sum(x*w for x, w in zip(features, weights, strict=True))


def fit(brain, rows):
    x = np.asarray([excite(brain, row["packets"]) for row in rows])
    y = np.asarray([row["target"] for row in rows])
    return np.linalg.solve(x.T @ x + .001*np.eye(x.shape[1]), x.T @ y).round(9).tolist()


def measure(brain, weights, rows, controls=False, margin=5):
    results = []
    for row in rows:
        modes = ["normal"]
        if controls and row["kind"] in ("free", "blocked"):
            modes.extend(["cut", "restore", "reset", "swap", "shuffled"])
        forecasts = {m: predict(excite(brain, row["packets"], m), weights) for m in modes}
        results.append(dict(i=row["i"], kind=row["kind"], actual_mm=row["mm"],
                            target=row["target"], **forecasts))
    pairs = [(results[j], results[j+1]) for j in range(0, len(results), 5)]
    # Only matched commanded histories qualify for the repeat test.
    scored = [r for pair in pairs for r in pair]
    metrics = {}
    for mode in modes_for(scored[0]):
        metrics[mode] = dict(
            correct=sum(a[mode]-b[mode] >= margin for a,b in pairs),
            mae=mean(abs(r[mode]-r["target"]) for r in scored))
    metrics["persistence"] = mean(abs(r["target"]) for r in scored)
    metrics["constant"] = mean(abs(r["target"]-50) for r in scored)
    metrics["switch_mae"] = mean(abs(a["normal"])+abs(b["normal"]-a["target"]) for a,b in pairs)/2
    metrics["other_mean_mm"] = {k: mean(r["normal"] for r in results if r["kind"] == k)
                                for k in ("veto","wait","shove")}
    return dict(metrics=metrics, trials=results)


def modes_for(row):
    return [k for k in ("normal","cut","restore","reset","swap","shuffled") if k in row]


def passes(report, count):
    m = report["metrics"]
    return (m["normal"]["correct"] >= count and m["normal"]["mae"] < m["persistence"]
            and m["normal"]["mae"] < m["reset"]["mae"] and m["cut"]["correct"] < count
            and m["cut"]["mae"] > m["normal"]["mae"]
            and all(r["normal"] == r["restore"] for r in report["trials"] if "restore" in r))


def restart(board, weights, rows):
    import sys
    brain = FieldRunner(board)
    snapshots = []
    for row in rows:
        packets = row["packets"]
        snapshots.append(dict(state=excite(brain, packets, "save"),
                              packets=[None]*20 + packets[20:]))
    payload = dict(board=board, weights=weights, cases=snapshots)
    return json.loads(subprocess.check_output(
        [sys.executable, "-B", "-m", "pandora.travel_runtime"], cwd=ROOT, timeout=90,
        input=json.dumps(payload, allow_nan=False).encode()))


def investigate(seed, data, recorded, margin):
    # Compare on development data only. Freeze the chosen board before the separate exam.
    def school(dna):
        board = travel.grow(dna)
        brain = FieldRunner(board)
        weights = fit(brain, data["school"])
        dev = measure(brain, weights, data["development"], True, margin)
        return dict(genome=dna, weights=weights, development=dev, board=board)

    parent = school(travel.write(seed))
    candidates = [parent]
    work = []
    if not passes(parent["development"], 7):
        work.append(dict(source="independent evaluator", port="experience → recall",
                         limitation="The delayed connection failed its causal development test.",
                         test="Repeat after a longer delay and cut only the delayed signal."))
        candidates.append(school(travel.vary(parent["genome"], 14)))
    selected = min(candidates, key=lambda x: (
        not passes(x["development"], 7), x["development"]["metrics"]["normal"]["mae"]))
    brain = FieldRunner(selected["board"])
    weights = selected["weights"]
    exam = measure(brain, weights, data["exam"], True, margin)
    parent_exam = measure(FieldRunner(parent["board"]), parent["weights"], data["exam"], True, margin)
    replay = []
    for row in recorded:
        value = predict(excite(brain, row["packets"]), weights)
        asked = any(row["packets"][-1]["query"])
        replay.append(dict(id=row["id"], raw=value, forecast_mm=value if asked else None,
                           scope="unscored replay" if asked else "no direction to repeat"))
    resumed = restart(selected["board"], weights, data["exam"]+recorded)
    expected = [r["normal"] for r in exam["trials"]] + [r["raw"] for r in replay]
    if resumed != expected:
        raise ValueError("Field state failed to survive process restart")
    return dict(seed=seed, candidates=candidates, work=work, selected=selected["genome"],
                exam=exam, parent_exam=parent_exam, replay=replay, restarts=len(resumed),
                screen=passes(exam,20) and passes(selected["development"],7))

