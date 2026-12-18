"""Offline paired SPRK+ lamp audit. Supply a pair JSONL and its starting checkpoint."""
import argparse
from copy import deepcopy
import json
from math import dist
from pathlib import Path
from statistics import mean

from .partner_thump_memory import CORE, read
from .roam import reconnect
from .seam_births import worker
from sphero.partner_link import colors


def audit(trace, checkpoint):
    with trace.open(encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    if rows[0]["parent"] != json.loads(checkpoint.read_text(encoding="utf-8"))["checksum"]:
        raise ValueError("Wrong parent checkpoint")
    board, state = read(checkpoint, "yang")
    start = reconnect(state)
    samples = [r for r in rows if r["event"] == "sample"]
    packets = [r["perceived"] for r in samples]
    rgb = [r["link"]["rgb"] for r in samples]
    times = [r["host_t"] - samples[0]["host_t"] for r in samples]
    pos = [p["ports"]["position"] for p in packets]
    writes = list(range(0, len(samples), 4))
    changes = []
    last = None
    for i, p in enumerate(packets):
        x = p["ports"].get("applied_leds")
        if x != last:
            changes.append((i, x))
            last = x
    if [x for i, x in changes] != [rgb[i] for i in writes]:
        raise ValueError("Write cadence differs from this run")
    peaks = sorted(sorted(writes, key=lambda i: -rgb[i][-1])[:2])
    print("sample, write candidates, replies", len(samples), len(writes), len(changes))
    print("peak frame, selection and reply seconds, blue level")
    for i in peaks:
        print(i, round(times[i], 3), round(times[changes[i//4][0]], 3), rgb[i][-1])
    print("messages", sum("message" in p["ports"] for p in packets))
    print("ear events", [i for i, r in enumerate(samples) if r["brain"]["thump"]["hit"]])
    # Separate progress from mere elapsed time using the preceding two seconds.
    for lo, hi in [(2, 8), (8, 18), (18, 48)]:
        ids = [i for i in writes if lo <= times[i] < hi]
        if ids:
            spans = [dist(pos[i], pos[min(range(i+1), key=lambda j: abs(times[i]-2-times[j]))])
                     for i in ids]
            print(lo, hi, "n, mean displacement cm, mean blue, max blue",
                  len(ids), round(100*mean(spans), 1), round(mean(rgb[i][-1] for i in ids), 2),
                  max(rgb[i][-1] for i in ids))

    def blue(row):
        return row["actions"]["back"][2]

    with worker(CORE) as run:
        def replay(s, ps, **cuts):
            return run(board, s, ps, eye=True, **cuts)

        base = replay(start, packets)["rows"]
        if ([colors("yang", r["actions"]) for r in base] != rgb or
                any(r["voice"] != s["voice"] or r["heading"] != s["brain"]["heading"]
                    for r, s in zip(base, samples))):
            raise ValueError("Cannot reproduce live history")
        print("Full replay matched RGB, voice and heading")
        # Compare single-tick removals at the peaks with ordinary write slots.
        prior, cursor = start, 0
        effects = []
        for i in writes:
            if cursor < i:
                prior = replay(prior, packets[cursor:i])["state"]
            tick = packets[i:i+1]
            restored = replay(prior, tick)
            actual = restored["rows"][0]["actions"]
            if actual != base[i]["actions"]:
                print("restart differences", i, {k: (v, base[i]["actions"][k])
                      for k, v in actual.items() if v != base[i]["actions"][k]})
                if colors("yang", actual) != rgb[i]:
                    raise ValueError("Write-slot lamp restart drift")
            levels = [blue(replay(prior, tick, **cut)["rows"][0])
                      for cut in (dict(silent=True), dict(short=True), dict(forecast=True))]
            effects.append([blue(base[i])-x for x in levels])
            if i in peaks:
                print("frame, intact, silent, fast only, no forecast", i, blue(base[i]), *levels)
            cursor, prior = i+1, restored["state"]
        other = [e[0] for i, e in zip(writes, effects) if i not in peaks]
        print("other slots signed Aster contributions min mean max", min(other),
              round(mean(other), 2), max(other))
        controls = dict(deaf=dict(deaf=True), thump=dict(muteThump=True),
                        chart=dict(muteChart=True), aster=dict(silent=True),
                        led_feedback=dict(sensor="applied_leds"))
        shifted = deepcopy(packets)
        occupied = [p["ports"] for p in shifted if "message" in p["ports"]]
        codes = [p["message"] for p in occupied]
        for port, code in zip(occupied, codes[1:] + codes[:1]):
            port["message"] = code
        print("Full history control, peak levels, changed write slots, mean absolute change")
        for name, cut in dict(**controls, rotated_codes={}).items():
            trial = replay(start, shifted if name == "rotated_codes" else packets, **cut)["rows"]
            delta = [abs(blue(trial[i])-blue(base[i])) for i in writes]
            print(name, [blue(trial[i]) for i in peaks], sum(bool(x) for x in delta),
                  round(mean(delta), 2))
        # Restore the actual state before each short intervention.
        for i in peaks:
            for n in (1, 4, 12):
                j = max(0, i+1-n)
                s = replay(start, packets[:j])["state"] if j else start
                local = packets[j:i+1]
                result = {}
                for name, cut in dict(intact={}, **controls, rotated_codes={}).items():
                    ps = shifted[j:i+1] if name == "rotated_codes" else local
                    result[name] = blue(replay(s, ps, **cut)["rows"][-1])
                if result["intact"] != blue(base[i]):
                    raise ValueError("Restart drift")
                print("frame, preceding ticks including frame", i, n, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("checkpoint", type=Path)
    audit(**vars(parser.parse_args()))
