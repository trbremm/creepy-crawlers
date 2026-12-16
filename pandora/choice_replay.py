"""Export just the seven public replay traces and compiled first want."""
import json
from .first_body import MODEL, ROOT, choose, assess, require
from .workbench import recording
from sphero.light import reading


def build():
    folder = ROOT / "spawn/local/first-body-1"
    settings = json.loads((MODEL / "settings.json").read_bytes())
    episodes, trials = [], []
    for i in range(7):
        decision = choose(episodes)
        require(decision == json.loads((folder / f"decision-{i}.json").read_bytes()), "Choice changed")
        _, _, raw = recording(12+i)
        require(raw == (folder / f"choice-{i}.jsonl").read_bytes(), "Recording mismatch")
        rows = list(map(json.loads, raw.splitlines()))
        outcome = assess(rows, decision["action"])
        episodes.append(outcome)
        samples = [r for r in rows if r["event"] == "sample"]
        trials.append(dict(**outcome, session=12+i, scores=decision["priorities"],
                           cut=decision["withoutProgress"],
                           lightSeries=[reading(r["raw"]) for r in samples],
                           times=[r["sample"]["t"] for r in samples]))
    data = dict(trials=trials, plan=settings["plan"], program=settings["program"])
    (ROOT / "pandora/choices.json").write_text(json.dumps(data, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    build()
