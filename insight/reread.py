"""Standalone #821 reader. Run python -B -m insight.reread from the repo root."""
import json
from pathlib import Path
import subprocess

from pandora import read_gate, reread
from . import harvest


def bindings():
    counts = {}
    for name in ("shelf", "grown"):
        path = f"insight/{name}.json"
        data = json.loads(Path(path).read_bytes())
        assert data == json.loads(subprocess.check_output(["git", "show", f"e8d821d68:{path}"]))
        assert "seam-reread" not in data["studies"]
        counts[name] = len(data["studies"])
    rules = list(harvest.templates(data))
    for study in ("seam-reread", "eraser-events", "seam-select", "seam-meaning-query"):
        record = json.loads(Path(f"experiments/{study}.json").read_bytes())
        status = harvest.bind(dict(record, kind="authored"), rules)["status"]
        assert status == ("unmapped" if study == "seam-reread" else "verified")
    return counts


def measure(rows, trials):
    totals = {}
    for row, t in zip(rows, trials, strict=True):
        want = sum(row["answers"], [])
        mute = [None] * len(want)
        first = t["first"] == want
        same = t["same"]
        complete = (same and t["prefix"] and t["intact"] and first
                    and t["silent"] == t["again"] == t["restart"] == want)
        flags = dict(prefix=t["prefix"], same=same, first=first, silent=t["silent"] == want,
                     correct_despite_drift=first and not same, intact=t["intact"],
                     restart=t["restart"] == want, complete=complete,
                     cut_silent=t["cutFirst"] == mute, cut_stable=t["cutStable"],
                     late_cut_silent=t["cut"] == mute)
        for key, value in flags.items():
            totals[key] = totals.get(key, 0) + value
    return totals


def compare(seed):
    pupil = json.loads((reread.LAB / f"{seed}-learned.json").read_bytes())
    original = pupil.pop("protect")
    rows = reread.split(seed)[1]
    reference = json.loads((reread.LAB / "gate.json").read_bytes())[str(seed)]
    packet = dict(board=reread.dna.grow(pupil["gene"]), links=pupil["links"],
                  streams=[r["observations"] for r in rows])
    result = {"held": len(rows)}
    for arm in ("forward", "reverse"):
        gate = read_gate.calibrate(pupil, arm == "reverse")
        assert gate == reference[arm]
        if arm == "forward":
            assert original == gate["protect"]
        normal, forced = zip(*reread.worker(dict(packet, protect=gate["protect"])), strict=True)
        result[arm] = dict(gate=gate, scores=measure(rows, normal))
        if arm == "forward":
            result["erosion"] = measure(rows, forced)
            erosion = forced
        else:
            result["reverse_matches_erosion"] = sum(
                a == b for a, b in zip(normal, erosion, strict=True))
    return result


if __name__ == "__main__":
    report = {"prior": bindings()}
    for seed in (11, 29, 47):
        report[str(seed)] = compare(seed)
    print(json.dumps(report, indent=2))
