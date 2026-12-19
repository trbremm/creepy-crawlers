"""Audit one #821 route. Run at e8d821d68 with this module present."""
import json
from pathlib import Path
import subprocess

from erasure.events import live
from pandora import reread, read_gate


def load(path):
    return json.loads(Path(path).read_bytes())


def mappings():
    current = load("insight/grown.json")
    manual = load("insight/shelf.json")
    for name, shelf in (("grown", current), ("shelf", manual)):
        old = json.loads(subprocess.check_output(
            ["git", "show", f"4ab0f71b0:insight/{name}.json"]))
        for key in ("studies", "proofs", "recipes"):
            for k, v in old.get(key, {}).items():
                assert shelf[key][k] == v
        assert "seam-reread" not in shelf["studies"]
    assert {"seam-select", "seam-meaning-query", "eraser-events"} <= current["studies"].keys()
    from insight import harvest
    rules = list(harvest.templates(current))
    for study in ("seam-reread", "eraser-events", "seam-select", "seam-meaning-query"):
        record = load(f"experiments/{study}.json")
        status = harvest.bind(dict(record, kind="authored"), rules)["status"]
        assert status == ("unmapped" if study == "seam-reread" else "verified")
    print("verified/manual", len(current["studies"]), len(manual["studies"]), flush=True)


def controls():
    models = live.replay(load(live.HERE / "results.json"))
    assert models == load(live.HERE / "live.json")
    for arm in ("selected", "cut", "swap", "silent"):
        print(arm, {role: sum(r["both"] for m in models for r in m[arm] if r["role"] == role)
                    for role in ("copy", "count")}, flush=True)
    ref = load(reread.LAB / "gate.json")
    for seed in (11, 29, 47):
        pupil = load(reread.LAB / f"{seed}-learned.json")
        raw = {k: v for k, v in pupil.items() if k != "protect"}
        forward, reverse = [read_gate.calibrate(raw, flip) for flip in (False, True)]
        scores = reread.test(pupil, reread.split(seed)[1])
        assert dict(forward=forward, reverse=reverse, scores=scores) == ref[str(seed)]
        assert forward["protect"] == pupil["protect"] and not reverse["protect"]
        print(seed, scores, flush=True)


if __name__ == "__main__":
    mappings()
    controls()
