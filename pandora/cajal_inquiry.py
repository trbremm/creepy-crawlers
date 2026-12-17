"""Two touches to locate a single hidden break in a layered network."""
import json
from pathlib import Path
import random

from mendel import cajal, voice
from .cajal_school import SEEDS, digest, offline

GOAL = "Let's give Cajal an unfamiliar network with several possible faults and a limited number of probes. Let him decide what to investigate next."
TRAIN = 2400
EXAM = 120


def worlds(seed, count, fresh=False):
    if count % 4:
        raise ValueError("Use full quartets")
    edges = voice.grow(voice.write("spark"))["voice"]["edges"]
    rng = random.Random(seed)
    trials = []
    for _ in range(count//4):
        # Remove one axial link per sheet in lessons, three on fresh meshes.
        missing = [k for k, e in enumerate(edges) if not e[2] and rng.random() < (.25 if fresh else .05)]
        for layer in range(4):
            choices = [k for k, (a, _, axial, _) in enumerate(edges) if axial and a//25 == layer]
            missing.extend(rng.sample(choices, 3 if fresh else 1))
        case = dict(missing=missing, gain=rng.uniform(.94, 1.06),
                    noise=[rng.uniform(-.02, .02) for _ in range(3)])
        trials.extend(dict(case, fault=i) for i in range(4))
    if not fresh:
        rng.shuffle(trials)
    return trials


def run(board, jobs):
    results = offline(board, jobs, inquiry=True)
    for job, result in zip(jobs, results, strict=True):
        for trial, row in zip(job["trials"], result["rows"], strict=True):
            fault, a, x, b, y, report, reward = row
            if (fault != trial["fault"] or a not in range(3) or b not in range(3)
                    or report not in range(4) or reward != ((1 if report == fault else -1)
                                                            if job.get("teach") else 0)):
                raise ValueError("Unexpected inquiry transcript")
            for tap, reading in ((a, x), (b, y)):
                if (reading > .5) != (tap < fault):
                    raise ValueError("Unresolved sensor range")
        if not job.get("teach") and "saved" in job and result["state"]["banks"] != job["saved"]["banks"]:
            raise ValueError("Exam changed the brain")
    return results


def score(rows):
    return sum(r[0] == r[5] for r in rows)


def school(seed):
    gene = cajal.investigator(seed)
    board = cajal.grow(gene)
    lessons = worlds(seed+10000, TRAIN)
    exam = worlds(seed+50000, EXAM, True)
    mid = TRAIN//2
    whole, half = run(board, [dict(trials=t, teach=True) for t in (lessons, lessons[:mid])])
    arms = dict(live={}, blind_choice={"blindChoice": True}, erase={"erase": True},
                deaf={"deaf": True}, split={"split": True},
                fixed01={"fixed": [0, 1]}, fixed02={"fixed": [0, 2]}, fixed12={"fixed": [1, 2]})
    jobs = [dict(trials=exam, saved=whole["state"], cut=c) for c in arms.values()]
    resumed, newborn, *runs = run(board, [dict(trials=lessons[mid:], saved=half["state"], teach=True),
                                         dict(trials=exam), *jobs])
    if resumed["state"] != whole["state"] or resumed["rows"] != whole["rows"][mid:]:
        raise ValueError("Learning changed across restart")
    results = dict(zip(arms, runs, strict=True), newborn=newborn)
    if any(a[:3] != b[:3] for a, b in zip(runs[0]["rows"], runs[1]["rows"], strict=True)):
        raise ValueError("Choice intervention changed first touch")
    return dict(genome=gene, checkpoint=whole["state"], restart=mid, board_sha256=digest(board),
                training=digest(whole["rows"]), exam=digest(exam), examples=runs[0]["examples"],
                blocks=[score(whole["rows"][i:i+200]) for i in range(0, TRAIN, 200)],
                scores={k: score(v["rows"]) for k, v in results.items()},
                traces={k: digest(v["rows"]) for k, v in results.items()}, rows=runs[0]["rows"])


def investigate(seed, network, blind=False):
    """Four matched copies, changing only the broken seam."""
    if seed not in SEEDS:
        raise ValueError("Unknown investigator")
    path = Path(__file__).resolve().parents[1] / f"cajal/inquiry/{seed}.json"
    pupil = json.loads(path.read_bytes())
    board = cajal.grow(cajal.investigator(seed))
    if digest(board) != pupil["board_sha256"]:
        raise ValueError("Different investigator")
    cases = worlds(1000000+abs(network), 4, True)
    results = run(board, [dict(saved=pupil["checkpoint"], trials=[case],
                               cut={"blindChoice": blind}) for case in cases])
    lines = ["source --1-- A --2-- B --3-- C --4-- end",
             "break | first reading | next reading | report"]
    for result in results:
        fault, a, x, b, y, report, _ = result["rows"][0]
        lines.append(f'  {fault+1}   |   {"ABC"[a]} {x:+.3f}    |   {"ABC"[b]} {y:+.3f}   |   {report+1}')
    return "\n".join(lines)


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Different inquiry goal")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name + ".json")
        if replay:
            if digest(json.loads(path.read_bytes())) != digest(data):
                raise ValueError("Replay mismatch in " + name)
        else:
            path.write_text(json.dumps(data, allow_nan=False) + "\n", encoding="utf8")

    record("request", dict(operation="pandora/cajal_inquiry.py", request=request,
                           body="Lab", seeds=SEEDS, hardware=False, lessons=TRAIN, exam=EXAM))
    record("genome", cajal.investigator())
    scores = {}
    for seed in SEEDS:
        result = school(seed)
        record(str(seed), result)
        scores[str(seed)] = result["scores"]
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
