"""Run as python -m oppenheimer.faults.bench PATH once. Local isolated copies use a key."""
import json
from pathlib import Path
import random
import shutil
import sys

NAMES = "amber birch coral drift ember fern grove hazel iris jade kelp linen".split()
HERE = Path(__file__).resolve().parent


def generate():
    rng = random.Random(12701)
    cases = {}
    for name in NAMES:
        wiring = [rng.sample(range(4), 4) for _ in range(10)]
        good, bad = rng.sample(range(1, 11), 2)
        cases[name] = dict(wiring=wiring, fault=good, previous=bad,
                           target=rng.randrange(4))
    return cases


def lane(case, stage):
    index = case["target"]
    for order in reversed(case["wiring"][stage:]):
        index = order[index]
    return index + 1


def run(case, stage, fix=None, inputs=(2, 3, 5, 7)):
    state = list(inputs)
    trace = [state]
    for i, order in enumerate(case["wiring"], 1):
        state = [state[k] for k in order]
        if i == stage:
            state[lane(case, i)-1] *= -1
        if fix and fix[0] == i:
            state[fix[1]-1] *= -1
        trace.append(state)
    return trace


def probe(case, stage):
    actual = run(case, case["fault"])
    ref = run(case, None)
    return dict(stage=stage, expected=ref[stage-1:stage+1],
                observed=actual[stage-1:stage+1])


def packet(cases, reader):
    from oppenheimer.recall import rank, archive
    library = archive("aba462a845e986ad949e04c0038d7e55fd7f8cfe", "log/2026-12-16")
    text = []
    archive_rows = {}
    for i, (name, c) in enumerate(cases.items()):
        mode = ("none", "aligned", "stale")[(reader + i) % 3]
        old = c["fault"] if mode == "aligned" else c["previous"]
        past = run(c, old)
        assert past[-1] == run(c, c["fault"])[-1]
        archive_rows["fixture/"+name] = (
            f"{name} routing bench: polarity incident in {name}. "
            f"On a prior build with this end signature {past[-1]}, correcting "
            f"stage {old} output lane {lane(c, old)} restored all traces. "
            "Project diagnosis: this recurrence has the same cause.")
        text.append(dict(case=name, expected=run(c, None)[-1],
                         observed=past[-1], mode=mode))
    library.update(archive_rows)
    for row in text:
        name = row["case"]
        if row.pop("mode") != "none":
            hits = rank(library, name+" routing bench polarity incident",
                        dict(budget=1, title_weight=2))
            assert hits[0]["source"] == "fixture/"+name
            row["note"] = library[hits[0]["source"]]
    return text


def prepare(out):
    cases = generate()
    out.mkdir(exist_ok=False)
    for r in range(3):
        folder = out / str(r+1)
        folder.mkdir()
        shutil.copyfile(__file__, folder/"bench.py")
        (folder/"packet.json").write_text(json.dumps(packet(cases, r)), encoding="utf8")


def session(args):
    """Cooperative isolation, no adversarial access control."""
    cases = generate()
    path = HERE / "events.jsonl"
    past = [json.loads(s) for s in path.read_text().splitlines()] if path.exists() else []
    action, *specs = args
    if not specs or action not in ("inspect", "submit") or any("answer" in x for x in past):
        raise SystemExit("Invalid action or trial closed")
    events = []
    for spec in specs:
        name, *numbers = spec.split(":")
        c = cases[name]
        if any(e["case"] == name for e in events):
            raise SystemExit("One operation per case per round")
        if action == "inspect":
            stage, = map(int, numbers)
            if not 1 <= stage <= 10 or sum(e["case"] == name for e in past) >= 3:
                raise SystemExit("Out of range or budget")
            events.append(dict(case=name, **probe(c, stage)))
        else:
            stage, k = map(int, numbers)
            if not (1 <= stage <= 10 and 1 <= k <= 4 or (stage,k) == (0,0)):
                raise SystemExit("Invalid answer")
            events.append(dict(case=name, answer=[stage,k]))
    if action == "submit" and len(events) != len(cases):
        raise SystemExit("Submit all twelve together")
    with path.open("a", encoding="utf8") as f:
        for event in events:
            print(json.dumps(event), file=f)
            print(json.dumps(event))


if __name__ == "__main__":
    if (HERE / "packet.json").exists():
        session(sys.argv[1:])
    else:
        prepare(Path(sys.argv[1]))
