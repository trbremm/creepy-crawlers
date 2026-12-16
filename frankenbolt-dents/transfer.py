"""Replay a learned sign map in a fresh T1. Run from repository root."""
import json
import random
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mendel.heading import command_law
from sim import birth, gap, heading, samples, vel, worker
from theory import board


def replay(call, body, bearing, rings_off):
    def run(state, frames, **cuts):
        return call(body, state, frames, rings=rings_off, **cuts)

    start = birth(body, 0)
    trained = run(start, samples(0, 20) + samples(20, 40, vel(bearing)))
    short = run(trained["state"], samples(60, 200))
    long = run(short["state"], samples(260, 1000))
    signs = short["state"]["seams"]["sign"]
    assert signs == long["state"]["seams"]["sign"]
    shuffled = signs.copy()
    random.Random(16122026 + bearing).shuffle(shuffled)

    def transplant(vector):
        state = dict(start, seams=dict(sign=vector, load=[0]*len(vector), count=0))
        return run(state, samples(0, 60), freeze=True)

    oriented = dict(body, bonds=[[j, i, length] if s < 0 else [i, j, length]
                                for (i, j, length), s in zip(body["bonds"], signs, strict=True)])
    predicted = command_law(oriented, steps=60, rings=not rings_off)[-1]
    fresh = transplant(signs)
    def next_row(source, donor):
        state = dict(source["state"], activity=donor["state"]["activity"])
        return run(state, samples(round(state["time"]*10)+1, 1), freeze=True)["rows"][0]

    trained_next = next_row(long, long)
    fresh_next = next_row(fresh, fresh)
    rows = dict(next_trained=trained_next, next_fresh=fresh_next,
                fresh_with_trained=next_row(fresh, long), trained_with_fresh=next_row(long, fresh),
                early=short["rows"][-1], late=long["rows"][-1],
                copied=fresh["rows"][-1], shuffled=transplant(shuffled)["rows"][-1],
                reset=transplant([1]*len(signs))["rows"][-1])
    assert all(r["speed"] > .005 for r in rows.values())
    return dict(push=bearing, rings=not rings_off, reversed=[i for i,s in enumerate(signs) if s < 0],
                inputs=[trained_next["input"], fresh_next["input"]], law=predicted, **{k: heading(v) for k,v in rows.items()})


def main():
    body = board()
    records = []
    with worker() as call:
        for off in (False, True):
            group = [replay(call, body, a, off) for a in range(0, 360, 15)]
            records.extend(group)
            for key in ("early", "late", "law", "shuffled", "reset"):
                ref = "copied" if key in ("early", "late", "law") else "late"
                errors = [gap(r[key], r[ref]) for r in group]
                print("rings", not off, key, "median", median(errors), "max", max(errors))
    Path(__file__).with_suffix(".json").write_text(
        '[\n' + ',\n'.join(json.dumps(r, allow_nan=False) for r in records) + '\n]\n', encoding="utf8")


if __name__ == "__main__":
    main()
