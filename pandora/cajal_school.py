"""Pandora grows and schools Cajal on an offline two-socket bench."""
import hashlib
import json
from pathlib import Path
import random
import subprocess

from mendel import cajal, voice

ROOT = Path(__file__).resolve().parents[1]
GOAL = "Let's try growing Cajal himself through Pandora. Give him his own genome, a volumetric brain and a school where he can learn to understand connectivity."
FILES = ["pandora/cajal_school.mjs", "volumes/cajal.mjs", "volumes/voice.mjs"]
SEEDS = (11, 29, 47)
TRAIN, EXAM = 480, 160
WORKER = """
import net from 'node:net';
import {readFileSync} from 'node:fs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline')};
const {run}=await import('./pandora/cajal_school.mjs');
const {board, specimenMesh, jobs}=JSON.parse(readFileSync(0,'utf8'));
const results=jobs.map(job=>run({...job, board, specimenMesh}));
if(attempts)throw Error('network');
process.stdout.write(JSON.stringify({attempts, results}));
"""


def digest(obj):
    return hashlib.sha256(cajal.canonical(obj).encode()).hexdigest()


def offline(board, jobs, inquiry=False, branching=False):
    cajal.say_back(board)
    data = dict(board=board, specimenMesh=voice.grow(voice.write("spark"))["voice"], jobs=jobs)
    files = ["pandora/cajal_inquiry.mjs", "volumes/cajal_inquiry.mjs", "volumes/voice.mjs"] if inquiry else FILES
    if branching:
        files = ["pandora/cajal_stop.mjs", "volumes/cajal_stop.mjs", "volumes/voice.mjs"]
    script = WORKER.replace(FILES[0], files[0])
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in files],
           "--input-type=module", "-e", script]
    result = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(data).encode()))
    if result["attempts"] != 0:
        raise ValueError("Network attempt")
    return result["results"]


def worker(board, jobs):
    results = offline(board, jobs)
    for job, result_row in zip(jobs, results, strict=True):
        # Independent scoring from the original specimens and the emitted commands.
        correct = right = 0
        for t, row in zip(job["trials"], result_row["rows"], strict=True):
            actual, chosen, delivered, voltage, report, reward = row
            cable = None if job.get("cut", {}).get("unplug") else t["sockets"][chosen]
            ok = report == (int(t["intact"]) ^ int(job.get("invert", False)))
            if (actual != t["intact"] or delivered != cable or
                    reward != ((1 if ok else -1) if job.get("teach") and not t.get("blind") else 0)):
                raise ValueError("Bench transcript mismatch")
            correct += ok
            right += chosen
        if (correct, right) != (result_row["correct"], result_row["right"]):
            raise ValueError("Independent score disagrees")
    return results


def panel(seed, count, fresh=False, swap=False, reverse=False):
    rng = random.Random(seed)
    trials = []
    for _ in range(count//2):
        sockets = [4, rng.choice([1, 3])] if fresh else [0, 2]
        if swap:
            sockets.reverse()
        gain = rng.uniform(.8, 1.2) * (-1 if reverse else 1)
        item = dict(sockets=sockets, gain=gain, noise=rng.uniform(-.001, .001),
                    layer=rng.randrange(7) if fresh else None, axis=rng.choice([1, 5]))
        trials.extend(dict(item, intact=v) for v in (False, True))
    rng.shuffle(trials)
    return trials


def school(seed):
    genome = cajal.write(seed)
    board = cajal.grow(genome)
    lessons = panel(seed+100, TRAIN)
    exam = panel(seed+500, EXAM, fresh=True)
    mid = TRAIN//2
    normal = dict(trials=lessons, teach=True)
    whole, half, frozen, swapped, inverted = worker(board, [
        normal, dict(normal, trials=lessons[:mid]), dict(normal, cut={"freeze": True}),
        dict(normal, trials=panel(seed+100, TRAIN, swap=True)), dict(normal, invert=True)])
    # New Node process, including RNG and the slow plastic contacts.
    resumed, = worker(board, [dict(normal, saved=half["state"], trials=lessons[mid:])])
    if whole["state"] != resumed["state"] or whole["rows"][mid:] != resumed["rows"]:
        raise ValueError("Learning changed across restart")
    trained = whole["state"]
    swap_exam = panel(seed+500, EXAM, fresh=True, swap=True)
    jobs = dict(learned={}, no_writes=dict(saved=frozen["state"]),
                erased=dict(saved={**trained, "probe":frozen["state"]["probe"],
                                   "report":frozen["state"]["report"]}),
                erase_probe=dict(saved={**trained, "probe":frozen["state"]["probe"]}),
                erase_report=dict(saved={**trained, "report":frozen["state"]["report"]}),
                deaf=dict(cut={"deaf":True}), split_brain=dict(cut={"split":True}),
                no_drive=dict(cut={"drive":True}), no_motor=dict(cut={"motor":True}),
                unplugged=dict(cut={"unplug":True}), swapped=dict(trials=swap_exam),
                swapped_school=dict(trials=swap_exam, saved=swapped["state"]),
                opposite_school=dict(saved=inverted["state"], invert=True),
                reversed_voltage=dict(trials=panel(seed+500, EXAM, fresh=True, reverse=True)),
                original_sockets=dict(trials=panel(seed+500, EXAM)), restored={})
    batch = [dict(dict(saved=trained, trials=exam), **j) for j in jobs.values()]
    runs = dict(zip(jobs, worker(board, batch), strict=True))
    if runs["learned"] != runs["restored"]:
        raise ValueError("Restored run drift")
    for run, job in zip(runs.values(), batch, strict=True):
        for key in ("probe", "report"):
            if run["state"][key] != job["saved"][key]:
                raise ValueError("Exam changed plastic contacts")
    def score(run):
        return dict(correct=run["correct"], right=run["right"], transcript=digest(run["rows"]))
    return dict(genome=genome, board_sha256=digest(board), checkpoint=trained,
                first=whole["samples"][0], last=whole["samples"][-1],
                training_sha256=digest(whole["rows"]), restart_at=mid, attempted_connections=0,
                training_blocks=[sum(r[-1]>0 for r in whole["rows"][i:i+80])
                                 for i in range(0, TRAIN, 80)],
                exam={name:score(run) for name,run in runs.items()},
                examples=runs["learned"]["samples"], reports=runs["learned"]["rows"])


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("This school is scoped to the recorded Cajal request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, value):
        path = folder / (name+".json")
        if replay:
            if cajal.canonical(json.loads(path.read_bytes())) != cajal.canonical(value):
                raise ValueError("Replay mismatch in "+name)
        else:
            path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n", encoding="utf8")

    record("genome", cajal.write(SEEDS[0]))
    record("request", dict(request=request, operation="pandora/cajal_school.py", body="Lab",
                           hardware=False, seeds=SEEDS, training=TRAIN, exam=EXAM))
    scores = {}
    for seed in SEEDS:
        result = school(seed)
        record(str(seed), result)
        scores[str(seed)] = {key:[arm["correct"],arm["right"]] for key,arm in result["exam"].items()}
    record("scores", scores)
    return dict(columns=["correct", "right socket"], trials=EXAM, scores=scores)


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(json.loads((Path(folder)/"request.json").read_bytes())["request"], folder, True)


def bench(seed, sockets, cut=None, newborn=False):
    """Two fresh copies of the same mind. The only difference is the specimen seam."""
    path = ROOT / "cajal" / "school" / (str(seed)+".json")
    if seed not in SEEDS or len(sockets) != 2 or any(i not in range(8) for i in sockets):
        raise ValueError("Unknown founder or socket")
    pupil = json.loads(path.read_bytes())
    board = cajal.grow(pupil["genome"])
    if digest(board) != pupil["board_sha256"] or pupil["genome"] != cajal.write(seed):
        raise ValueError("Different pupil")
    job = dict(cut={cut:True} if cut else {})
    if not newborn:
        job["saved"] = pupil["checkpoint"]
    runs = worker(board, [
        dict(job, trials=[dict(sockets=sockets, intact=flag, gain=1, noise=0, layer=None)])
        for flag in (True, False)])
    outcomes = {}
    for key, run in zip(("intact", "severed"), runs, strict=True):
        trial = run["samples"][0]
        outcomes[key] = dict(voltage=trial["voltage"],
                             p_intact=trial["trace"]["report"]["probability"],
                             answer="intact" if trial["report"] else "severed")
    first = runs[0]["samples"][0]
    return dict(seed=seed, newborn=newborn, sockets=sockets, cut=cut,
                p_right=first["trace"]["probe"]["probability"],
                requested=first["requested"], delivered_channel=first["delivered"],
                specimens=outcomes)
