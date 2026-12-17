"""A reversible, paid intervention on a second simulated fork."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from mendel import scholar
from .mendel_school import PRICE, ROOT, SEEDS, digest, panel, score, worker
from .cajal_stop import worlds

GOAL = "Keep developing this further"
FEE = .20
TRAIN = 160
EXAM = 2


def totals(rows):
    tests = sum(r[11] is not None for r in rows)
    return dict(score(rows), tests=tests, extra_touches=sum(r[14] for r in rows),
                changed=sum(r[15] != r[4] for r in rows),
                net_after_fee=round((sum(sum(r[7:10])-PRICE*(r[2] is not None)
                                        for r in rows)-FEE*tests)/len(rows), 5))


def school(seed, replay=False):
    gene = scholar.experimental(seed)
    board = scholar.grow(gene)
    lessons = panel(12000+seed, TRAIN)
    exam = panel(15000+seed, EXAM, True)
    mid = len(lessons)//2
    normal = dict(trials=lessons, teach=True, price=PRICE, fee=FEE)
    if replay:
        learned, = worker(board, [normal])
    else:
        first, = worker(board, [dict(normal, trials=lessons[:mid])])
        learned, = worker(board, [dict(normal, trials=lessons[mid:], saved=first["state"])])
        learned["rows"] = first["rows"]+learned["rows"]
    arms = dict(live={}, skip={"skip": True}, opposite={"opposite": True},
                block={"block": True}, always={"must": True}, restore={})
    jobs = [dict(trials=exam, saved=learned["state"], price=PRICE, fee=FEE, cut=cut)
            for cut in arms.values()]
    runs = dict(zip(arms, worker(board, jobs), strict=True))
    if runs["live"] != runs["restore"]:
        raise ValueError("Restored run drift")
    groups = {"ambiguous": [], "other": []}
    for i, (w, row) in enumerate(zip(exam, runs["live"]["rows"], strict=True)):
        for arm in ("block", "opposite"):
            other = runs[arm]["rows"][i]
            if other[:4] != row[:4] or other[11] != row[11] or other[15:] != row[15:]:
                raise ValueError("Intervention affected a prior decision")
        if runs["skip"]["rows"][i][4] != row[15]:
            raise ValueError("Unassisted proposal changed")
        hidden = w["variable"] and (bool(row[0]&1) == bool(row[0]&4)) and w["target"] != 1
        groups["ambiguous" if hidden else "other"].append(row)
    return dict(genome=gene, board=digest(board), checkpoint=learned["state"], restart=mid,
                training=digest(learned["rows"]), exam=digest(exam),
                groups={k: totals(v) for k, v in groups.items()},
                scores={k: totals(v["rows"]) for k, v in runs.items()},
                traces={k: digest(v["rows"]) for k, v in runs.items()},
                rows=runs["live"]["rows"], examples=runs["live"]["examples"])


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Different continuation request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name+".json")
        if replay:
            if digest(json.loads(path.read_bytes())) != digest(data):
                raise ValueError("Replay mismatch in "+name)
        else:
            path.write_text(json.dumps(data, allow_nan=False)+"\n", encoding="utf8")

    record("request", dict(operation="pandora/mendel_spare.py", request=request,
                           context="Give the Mendel pupil one reversible experiment on a spare fork",
                           body="Lab", seeds=SEEDS, hardware=False, lessons=96*TRAIN, exam=96*EXAM,
                           fee=FEE, price=PRICE, prior="mendel/school", advisor="cajal/stopping/29.json"))
    record("genome", scholar.experimental())
    scores = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for seed, result in zip(SEEDS, pool.map(lambda s: school(s, replay), SEEDS), strict=True):
            record(str(seed), result)
            scores[str(seed)] = result["scores"]
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)


def bench(seed, switches, target, control=None, practice=None):
    if practice not in (None, "slow", "practice"):
        raise ValueError("Invalid checkpoint stage")
    if (seed not in SEEDS or len(switches) != 3 or set(switches)-set("01")
            or target not in ("A","B","C") or control not in (None,"skip","opposite","block","must")):
        raise ValueError("Choose three binary switches and a branch A, B or C")
    recipe = sum(int(bit) << i for i, bit in enumerate(switches))
    stage = practice or "spare"
    pupil = json.loads((ROOT / f"mendel/{stage}/{seed}.json").read_bytes())
    board = scholar.grow(scholar.consolidation(seed) if stage == "slow" else scholar.experimental(seed))
    if digest(board) != pupil["board"]:
        raise ValueError("Different pupil")
    sample = worlds(900001, 8, True)[0]
    del sample["mask"]
    trials = [dict(sample, left=recipe ^ 4, right=recipe ^ 3, seam=2, variable=v, mirror=m,
                   target="ABC".index(target)) for v, m in ((False, False), (True, False), (True, True))]
    result, = worker(board, [dict(trials=trials, saved=pupil["checkpoint"], price=PRICE, fee=FEE,
                                  cut={control: True} if control else {})])

    def names(mask):
        return "".join(c for i, c in enumerate("ABC") if mask & (1 << i)) or "none"

    lines = [f"Switches {switches}, toggle {target}. Letters name disconnected branches.",
             f"Spare: {control or 'learned choice'}. Test and rollback cost {FEE:.2f} together.",
             "fixture         | original | initial | test | Cajal sees | restored | final | forecast / actual | success"]
    for label, r in zip(("fixed", "variable normal", "variable mirror"), result["rows"], strict=True):
        trial = "-" if r[11] is None else str(r[11]+1)
        reply = "-" if r[12] is None else names(r[12])
        lines.append(f"{label:15} | {names(r[0]):8} |    {r[15]+1}    | {trial:4} | {reply:10} | "
                     f"{names(r[13]):8} |   {r[4]+1}   | {names(r[5]):8} / {names(r[6]):6} | {bool(r[8])}")
    return "\n".join(lines)


def practice(seed, slow=False):
    """Continue all three pupils identically. Compare both ages on the same fresh panel."""
    board = scholar.grow(scholar.experimental(seed))
    previous = json.loads((ROOT / f"mendel/spare/{seed}.json").read_bytes())
    if previous["board"] != digest(board):
        raise ValueError("Different pupil")
    if slow:
        board = scholar.grow(scholar.consolidation(seed))
    job = dict(saved=previous["checkpoint"], trials=panel(18000+seed, 80),
               teach=True, price=PRICE, fee=FEE)
    more, = worker(board, [job])
    exam = panel(21000+seed, EXAM, True)
    live = dict(saved=more["state"], trials=exam, price=PRICE, fee=FEE)
    controls = dict(previous=dict(live, saved=previous["checkpoint"]), live=live,
                    skip=dict(live, cut={"skip": True}), opposite=dict(live, cut={"opposite": True}),
                    always=dict(live, cut={"must": True}))
    if slow:
        fresh = panel(24000+seed, EXAM, True)
        old = json.loads((ROOT / f"mendel/practice/{seed}.json").read_bytes())
        for label, saved in (("fresh_previous", previous["checkpoint"]),
                             ("fresh_fast", old["checkpoint"]), ("fresh_slow", more["state"])):
            controls[label] = dict(live, trials=fresh, saved=saved)
    results = dict(zip(controls, worker(board, list(controls.values())), strict=True))
    return dict(board=digest(board), checkpoint=more["state"], exam=digest(exam),
                training=digest(more["rows"]), rows=results["live"]["rows"],
                scores={k: totals(v["rows"]) for k, v in results.items()},
                traces={k: digest(v["rows"]) for k, v in results.items()})


def continue_school(folder, replay=False, slow=False):
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for seed, result in zip(SEEDS, pool.map(lambda s: practice(s, slow), SEEDS), strict=True):
            path = folder / f"{seed}.json"
            if replay:
                if digest(json.loads(path.read_bytes())) != digest(result):
                    raise ValueError("Practice drift")
            else:
                path.write_text(json.dumps(result, allow_nan=False)+"\n", encoding="utf8")
            print(seed, result["scores"]["live"])


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Continue Mendel's spare school for 7,680 trials")
    parser.add_argument("folder")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--slow", action="store_true")
    args = parser.parse_args()
    continue_school(args.folder, args.verify, args.slow)
