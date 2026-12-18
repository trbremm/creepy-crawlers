"""Offline pupil-matched benchmark. Give the CLI a fresh folder and result path."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from .hive_school import FIXED, call, room, plan, roster, worker_command, ROOT

SEEDS = list(range(6121, 6133))
ARMS = ("adaptive", "exchanged", "fixed", "newborn", "passive")
CASES = [(offset, [x, y]) for offset in ((.017, -.036), (-.034, .022), (.043, .029))
         for x in (.036, .264) for y in (.036, .194)]


def choose(rows):
    choice = plan(rows)
    if len(rows) == 4 and intervention(choice) is not None:
        choice.update(next=intervention(choice), reason="practice diagnosed cause")
    return choice


def train(job):
    folder, seed, arm, schedule = job
    rows, prior = [], None
    home = folder / f"{seed}-{arm}"
    home.mkdir(exist_ok=True)
    for i in range(6):
        choice = choose(rows) if schedule is None else dict(next=schedule[i], reason=arm)
        path = home / f"{i}.json"
        if path.exists():
            result = json.loads(path.read_bytes())
        else:
            result = room(seed, choice["next"], prior)
            path.write_text(json.dumps(result, allow_nan=False), encoding="utf8")
        prior = result["state"]
        if (result["row"]["mask"] != choice["next"] or prior["tick"] != 180*(i+1)
                or prior["memory"]["alignment"]["rests"] != i+1):
            raise ValueError("Check continuity")
        rows.append(dict(result["row"], choice=choice, checkpoint=sha256(path.read_bytes()).hexdigest()))
        print(seed, arm, i, choice["next"], flush=True)
    return dict(seed=seed, arm=arm, lessons=rows, schedule=[r["mask"] for r in rows])


def schools(folder, pool):
    jobs = [(folder, s, a, None if a == "adaptive" else FIXED) for s in SEEDS for a in ("adaptive", "fixed")]
    rows = list(pool.map(train, jobs))
    (folder/"schools.json").write_text(json.dumps(rows), encoding="utf8")
    return rows


def intervention(review):
    if review["status"] == "resolved" and review["candidates"][0] in range(1, 8):
        return review["candidates"][0]


def challenge():
    from .hive_school_rebuild import sequence
    results = []
    for cause in range(1, 8):
        rows = [dict(mask=m, places=5 if m&cause == cause else 12, stalls=0) for m in range(8)]
        review = plan(rows, True)
        proposed = intervention(review)
        if proposed != cause:
            raise ValueError("Diagnosis lost")
        results.append(dict(cause=cause, original=sequence(rows)["schedule"], practice=proposed))
    return results


def test(job):
    folder, seed, arm, school = job
    boards = roster(include_aurora=True)
    prior = None
    if school:
        path = folder/f"{seed}-{school['arm']}"/"5.json"
        if sha256(path.read_bytes()).hexdigest() != school["lessons"][-1]["checkpoint"]:
            raise ValueError("Changed school")
        prior = json.loads(path.read_bytes())["state"]
    cmd = worker_command(boards, "school")
    # Keep the original scorer and live roll; vary only the corner origin.
    src = (ROOT/"pandora"/"dreamscape_school.mjs").read_text(encoding="utf8")
    if (src.count("[.036,.036]") != 1 or
            cmd[-1].count("import {round} from './pandora/dreamscape_school.mjs';") != 1 or
            cmd[-1].count("const result=round(grow,JSON.parse(line));") != 1):
        raise ValueError("School geometry changed")
    src = src.replace("[.036,.036]", "arguments[1].origin").replace("from './dreamscape", "from './pandora/dreamscape")
    cmd[-1] = cmd[-1].replace("import {round} from './pandora/dreamscape_school.mjs';", src)
    cmd[-1] = cmd[-1].replace("const result=round(grow,JSON.parse(line));", """
      const {cases,...args}=JSON.parse(line);
      const result=cases.map(([offset,origin])=>round(grow,{...structuredClone(args),offset,origin}).row);
    """)
    results = call(cmd, dict(boards=boards, seed=seed, mask=7, prior=prior, cases=CASES, corner=True, passive=arm == "passive"))
    if len(results) != 12:
        raise ValueError("Incomplete test")
    row = dict(seed=seed, arm=arm, results=results)
    (folder/f"{seed}-{arm}-scores.json").write_text(json.dumps(row), encoding="utf8")
    print("tested", seed, arm, flush=True)
    return row


def swap(job):
    from shutil import copyfile
    folder, s, own, donor = job
    home = folder/f"{s}-exchanged"
    home.mkdir(exist_ok=True)
    # Reuse only this recipient's identical prefix. No donor tissue crosses pupils.
    for i, (a, b) in enumerate(zip(own["schedule"], donor["schedule"])):
        if a != b:
            break
        copyfile(folder/f"{s}-adaptive"/f"{i}.json", home/f"{i}.json")
    result = train((folder, s, "exchanged", donor["schedule"]))
    result["donor"] = donor["seed"]
    return result


def compare(rows):
    import random
    scores = {}
    summary = {}
    for arm in ARMS:
        members = [r for r in rows if r["arm"] == arm]
        scores[arm] = {r["seed"]:sum(x["first"] is not None for x in r["results"]) for r in members}
        if set(scores[arm]) != set(SEEDS) or len(members) != len(SEEDS):
            raise ValueError("Incomplete pairing")
        summary[arm] = dict(escapes=sum(scores[arm].values()),
            **{k:sum(x[k] for r in members for x in r["results"]) for k in ("places", "effort", "stalls")})
    intervals = {}
    # Resample whole childhoods, keeping the 12 cases and both arms paired.
    for arm in ("fixed", "exchanged"):
        delta = [scores["adaptive"][s]-scores[arm][s] for s in SEEDS]
        rng = random.Random(284)
        dist = sorted(sum(rng.choices(delta, k=12))/144 for _ in range(10000))
        intervals[arm] = [dist[249], dist[9750]]
    return summary, intervals


def run(folder):
    folder.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(max_workers=5) as pool:
        records = schools(folder, pool)
        own = {r["seed"]:r for r in records if r["arm"] == "adaptive"}
        records.extend(pool.map(swap, [(folder, s, own[s], own[SEEDS[(i+1)%12]]) for i, s in enumerate(SEEDS)]))
        by = {(r["seed"], r["arm"]):r for r in records}
        jobs = [(folder, s, a, by.get((s, a))) for s in SEEDS for a in ARMS]
        results = list(pool.map(test, jobs))
    summary, intervals = compare(results)
    count = len({tuple(r["schedule"]) for r in own.values()})
    return dict(seeds=SEEDS, cases=CASES, schools=records, trials=results, summary=summary,
                schedulesDistinct=count, intervals=intervals, challenge=challenge(),
                passed=count > 1 and all(lo > 0 for lo, _ in intervals.values()))


if __name__ == "__main__":
    if Path(sys.argv[2]).exists():
        raise FileExistsError(sys.argv[2])
    report = run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(report, indent=1, allow_nan=False)+"\n", encoding="utf8")
    print(report["summary"], report["intervals"], report["passed"])
