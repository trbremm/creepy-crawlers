"""Pandora grows a pupil alongside the deterministic Mendel compiler."""
import json
from pathlib import Path
import random
import subprocess

from mendel import scholar, cajal, voice
from .cajal_school import ROOT, WORKER, SEEDS, digest
from .cajal_stop import worlds

GOAL = "Do it"
PRICE = .16
TRAIN = 200
EXAM = 2


def panel(seed, repeats, fresh=False):
    rng = random.Random(seed)
    specimens = worlds(seed, repeats*96, fresh)
    trials = []
    for _ in range(repeats):
        for recipe in range(8):
            for fixture in range(4):
                for target in range(3):
                    # Reserve the second crossover position for the exam.
                    seam = 2 if fresh else 1
                    low = (1 << seam)-1
                    left = (recipe & low) | (rng.randrange(8) & ~low)
                    right = (recipe & ~low) | (rng.randrange(8) & low)
                    w = specimens.pop().copy()
                    del w["mask"]
                    trials.append(dict(w, left=left, right=right, seam=seam,
                                       variable=fixture>=2, mirror=fixture==3, target=target))
    rng.shuffle(trials)
    return trials


def worker(board, jobs):
    if digest(scholar.grow(board["gene"])) != digest(board):
        raise ValueError("Mendel growth drift")
    saved = json.loads((ROOT / "cajal/stopping/29.json").read_bytes())
    advisor = cajal.grow(cajal.branching(29))
    if digest(advisor) != saved["board_sha256"]:
        raise ValueError("Cajal growth drift")
    data = dict(board=board, jobs=jobs, specimenMesh=voice.grow(voice.write("spark"))["voice"],
                advisor=dict(board=advisor, state=saved["checkpoints"]["live"]))
    if "extra" in board:
        prior = json.loads((ROOT / f"mendel/school/{board['gene']['seed']}.json").read_bytes())
        if digest(dict(gene=prior["genome"], banks=board["banks"])) != prior["board"]:
            raise ValueError("Prior pupil drift")
        data["jobs"] = [dict(job, prior=prior["checkpoint"]) for job in jobs]
    files = ["pandora/mendel_school.mjs", "pandora/cajal_stop.mjs", "volumes/voice.mjs",
             "volumes/cajal_stop.mjs", "volumes/mendel.mjs"]
    script = WORKER.replace("pandora/cajal_school.mjs", files[0]).replace("board, specimenMesh", "board, advisor, specimenMesh")
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in files], "--input-type=module", "-e", script]
    out = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(data).encode()))
    if out["attempts"]:
        raise ValueError("Unexpected network access")
    for result, job in zip(out["results"], jobs, strict=True):
        if not job.get("teach") and "saved" in job:
            for a, b in zip(result["state"], job["saved"], strict=True):
                if a["weights"] != b["weights"]:
                    raise ValueError("Exam changed plastic contacts")
        for r, w in zip(result["rows"], job["trials"], strict=True):
            gene = scholar.inherit(w["left"], w["right"], w["seam"])
            before = scholar.fork(gene, w["mirror"])
            after = scholar.fork(gene, w["mirror"], r[4])
            expected = [r[3] == before, before ^ after == 1 << w["target"], r[5] == after]
            if "extra" in board:
                trial, observed, restored, touches, initial, baseline = r[11:17]
                if restored != before or baseline != scholar.fork(gene, w["mirror"], initial):
                    raise ValueError("Original or baseline changed")
                if trial is None:
                    if observed is not None or touches or initial != r[4]:
                        raise ValueError("Phantom test")
                else:
                    side = w["mirror"] ^ job.get("cut", {}).get("opposite", False)
                    if observed != scholar.fork(gene, side, trial) or not 1 <= touches <= 4:
                        raise ValueError("Spare measurement mismatch")
            if (r[0] != before or r[6] != after or r[7:10] != expected or
                    (r[2] is None) != (r[10] == 0) or not 0 <= r[10] <= 4):
                raise ValueError("Fork transcript drift")
    return out["results"]


def score(rows):
    return dict(n=len(rows), unaided=sum(r[0] == r[1] for r in rows),
                asked=sum(r[2] is not None for r in rows), touches=sum(r[10] for r in rows),
                anatomy=sum(r[7] for r in rows), edit=sum(r[8] for r in rows),
                forecast=sum(r[9] for r in rows),
                net=round(sum(sum(r[7:10])-PRICE*(r[2] is not None) for r in rows)/len(rows), 4))


def school(seed, replay=False):
    gene = scholar.write(seed)
    board = scholar.grow(gene)
    lessons = panel(6000+seed, TRAIN)
    exam = panel(9000+seed, EXAM, True)
    mid = len(lessons)//2
    normal = dict(trials=lessons, teach=True, price=PRICE)
    # Grow across a process boundary. Verify with a single uninterrupted life.
    if replay:
        learned, = worker(board, [normal])
    else:
        first, = worker(board, [dict(normal, trials=lessons[:mid])])
        learned, = worker(board, [dict(normal, trials=lessons[mid:], saved=first["state"])])
        learned["rows"] = first["rows"] + learned["rows"]
    trained = learned["state"]
    arms = dict(live={}, alone={"alone": True}, reverse={"reverse": True},
                split={"split": True}, restored={})
    jobs = [dict(trials=exam, saved=trained, price=PRICE, cut=cut) for cut in arms.values()]
    *runs, newborn = worker(board, jobs+[dict(trials=exam, price=PRICE)])
    if runs[0] != runs[-1]:
        raise ValueError("Restored run drift")
    for a, b in zip(runs[0]["rows"], runs[2]["rows"], strict=True):
        if a[:3] != b[:3]:
            raise ValueError("Changing reply changed the request")
    results = dict(zip(arms, runs, strict=True), newborn=newborn)
    groups = {"fixed": [], "informative": [], "hidden": [], "hidden_outer": []}
    for r, w in zip(runs[0]["rows"], exam, strict=True):
        hidden = bool(r[0] & 1) == bool(r[0] & 4)
        groups["fixed" if not w["variable"] else "hidden" if hidden else "informative"].append(r)
        if hidden and w["variable"] and w["target"] != 1:
            groups["hidden_outer"].append(r)
    return dict(genome=gene, board=digest(board), checkpoint=trained, restart=mid,
                training=digest(learned["rows"]), exam=digest(exam),
                groups={k: score(v) for k, v in groups.items()},
                scores={k: score(v["rows"]) for k, v in results.items()},
                traces={k: digest(v["rows"]) for k, v in results.items()},
                rows=runs[0]["rows"], examples=runs[0]["examples"])


def study(request, folder, replay=False):
    from concurrent.futures import ThreadPoolExecutor
    if request != GOAL:
        raise ValueError("Different pupil request")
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

    record("request", dict(operation="pandora/mendel_school.py", request=request,
                           context="Should we recreate mendel the same way next?",
                           body="Lab", seeds=SEEDS, hardware=False, lessons=96*TRAIN,
                           exam=96*EXAM, price=PRICE, advisor="cajal/stopping/29.json"))
    record("genome", scholar.write())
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


def bench(seed, switches, target, alone=False):
    """Two possible orientations for exactly the same inherited switches."""
    if seed not in SEEDS or len(switches) != 3 or set(switches)-set("01") or target not in ("A","B","C"):
        raise ValueError("Choose three binary switches and a branch A, B or C")
    recipe = sum(int(bit) << i for i, bit in enumerate(switches))
    pupil = json.loads((ROOT / f"mendel/school/{seed}.json").read_bytes())
    board = scholar.grow(scholar.write(seed))
    if digest(board) != pupil["board"]:
        raise ValueError("Different pupil")
    sample = worlds(900001, 8, True)[0]
    del sample["mask"]
    trials = [dict(sample, left=recipe ^ 4, right=recipe ^ 3, seam=2, variable=v, mirror=m,
                   target="ABC".index(target)) for v, m in ((False, False), (True, False), (True, True))]
    result, = worker(board, [dict(trials=trials, saved=pupil["checkpoint"], price=PRICE,
                                  cut={"alone": alone})])

    def missing(mask):
        return "".join(c for i, c in enumerate("ABC") if mask & (1 << i)) or "none"

    lines = [f"Switches {switches}, toggle {target}. Letters show disconnected branches.",
             "fixture         | unaided | Cajal | before guess/actual | switch | after guess/actual | success"]
    for label, r in zip(("fixed", "variable normal", "variable mirror"), result["rows"], strict=True):
        advice = "-" if r[2] is None else missing(r[2])
        lines.append(f"{label:15} | {missing(r[1]):7} | {advice:5} | {missing(r[3]):4} / {missing(r[0]):12} |"
                     f"   {r[4]+1}    | {missing(r[5]):4} / {missing(r[6]):11} | {bool(r[8])}")
    return "\n".join(lines)
