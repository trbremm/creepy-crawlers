"""Bounded retrospective investigation. No credentials, models or motor ports."""
import hashlib
import itertools
import json
import random
from pathlib import Path

from . import needs
from .catalog import ROOT, catalog, search
from .registry import bind

SCHOOL = "frankenbolt-aurora/school.json"
EXPOSURE = "frankenbolt-aurora/exposure.json"
NIGHT = "genesis/night/summary.json"
TRACE = "frankenbolt-aurora/lesson-trace.json"
TEACH = "frankenbolt-aurora/lesson-exchange.json"
GROW = "genesis/lesson-growth.json"
GOAL = "Which distinction survives from an experience to a later action?"


def collisions(rows, keys, target):
    """Same retained coordinates, opposite observations. Preserve source indices."""
    if len(rows) < 2 or not keys or target in keys or len(rows) > 256:
        raise ValueError("Require 2 to 256 observations and an independent readout")
    groups = {}
    for i, row in enumerate(rows):
        if any(row[k] is None for k in (*keys, target)):
            raise ValueError("Missing evidence")
        groups.setdefault(tuple(row[k] for k in keys), []).append(i)
    pairs = [list(pair) for indices in groups.values()
             for pair in itertools.combinations(indices, 2)]
    lost = [[i, j] for i, j in pairs if rows[i][target] != rows[j][target]]
    return dict(keys=keys, pairs=len(pairs), lost=lost)


def challenge(rows, kept, intervention, target):
    coarse = collisions(rows, kept, target)
    refined = collisions(rows, [*kept, intervention], target)
    return dict(rows=rows, observation=target, coarse=coarse, refined=refined,
                status="collision" if coarse["lost"] else
                "no repeats" if not coarse["pairs"] else "no observed collision")


def archives(school, exposure, night):
    from .hive_school import SEEDS
    forks = {x["seed"]: x["rows"] for x in school["forks"]}
    if sorted(forks) != list(SEEDS) or [r["seed"] for r in exposure] != list(SEEDS):
        raise ValueError("Missing or repeated nursery")
    grip = []
    for case in exposure:
        seed = case["seed"]
        full, = [r for r in forks[seed] if r["mask"] == 7]
        if full["slip"] != case["originalSlip"] or case["child"]["mask"] != 7:
            raise ValueError("Wrong baseline")
        for shifted, row in enumerate((full, case["child"])):
            grip.append(dict(seed=seed, room=row["mask"], shifted=shifted,
                             slipped=row["slip"] > 0))
    roster = set(itertools.product([11, 29, 47], "AB",
                                   ["dream", "open", "frozen", "cut", "quiet", "awake"]))
    if len(night) != len(roster) or {(r["seed"], r["twin"], r["arm"]) for r in night} != roster:
        raise ValueError("Incomplete Genesis night")
    sleep = [dict(seed=r["seed"], twin=r["twin"], events=r["events"],
                  arm=r["arm"], changed=r["changed"] > 0) for r in night]
    return {"grip": challenge(grip, ["room"], "shifted", "slipped"),
            "replay": challenge(sleep, ["events"], "arm", "changed")}


def dream(forks):
    """Leave a whole pupil out. Score only after all three proposals are sealed."""
    def weak(row):
        return row["places"] < 8 or row["stalls"] > 12

    def predicts(rule, mask):
        return rule != 8 and mask & rule == rule

    pupils = {}
    for fork in forks:
        rows = fork["rows"]
        if sorted(r["mask"] for r in rows) != list(range(8)):
            raise ValueError("Expected eight frozen forks")
        pupils[fork["seed"]] = [weak(r) for r in sorted(rows, key=lambda x: x["mask"])]
    trials = []
    for seed, actual in pupils.items():
        others = sorted(set(pupils) - {seed}, key=lambda k: (abs(k-seed), k))
        errors = [sum(predicts(m, i) != value for k in others
                      for i, value in enumerate(pupils[k])) for m in range(9)]
        winner = errors.index(min(errors))
        order = list(range(8))
        random.Random(seed).shuffle(order)
        proposed = dict(combine=[predicts(winner, i) for i in range(8)],
                        retrieve=pupils[others[0]], shuffle=[predicts(winner, i) for i in order])
        correct = {k: sum(x == y for x, y in zip(values, actual))
                   for k, values in proposed.items()}
        trials.append(dict(seed=seed, errors=errors, winner=winner, proposed=proposed,
                           actual=actual, correct=correct))
    return dict(trials=trials, correct={k: sum(t["correct"][k] for t in trials)
                                       for k in trials[0]["correct"]}, total=8*len(trials))


def investigate(rows):
    from .hive_school import plan
    # No held-out scores, hidden answers or action channel reach the planner.
    left = {r["mask"]: r for r in rows}
    seen, steps = [], []
    while True:
        reply = plan(seen, review=True)
        steps.append(reply)
        ask = reply["ask"]
        if ask is None:
            return steps
        if ask not in left:
            raise ValueError("Repeated probe or missing fork")
        seen.append(left.pop(ask))


def record(db, goal, questions):
    """Store unresolved needs only. Evidence does not auto-promote a capability."""
    visited = set()

    def walk(name, parent=None, depth=0):
        if name in visited or depth > 4:
            raise ValueError("Cyclic, duplicate or over-depth investigation")
        visited.add(name)
        entry = questions[name]
        children = entry.get("children", [])
        if len(children) > 3:
            raise ValueError("Too many parallel needs")
        key = needs.remember(db, dict(goal=goal, operation=name, **entry), "recursive-lab")
        if parent is not None:
            with db:
                needs.link(db, parent, dict(related=key, relation="requires",
                                            reason=entry["question"]))
        for child in children:
            walk(child, key, depth+1)
    walk("root")
    return [dict(operation=r["operation"], blocked=r["blocked"]) for r in needs.overview(db)]



def assess(trace, growth, exchange):
    from .hive_school import SEEDS
    results = {}
    if trace:
        rows = trace["rows"]
        if [r["seed"] for r in rows] != list(SEEDS):
            raise ValueError("Incomplete traces")
        results["trace"] = {k: sum(r[k] is True for r in rows) for k in (
            "sensorChanged", "memoryChanged", "movementChanged", "cutMatched", "restartMatched")}
        results["trace"]["exposed"] = sum(r["shiftedSlip"] > r["originalSlip"] for r in rows)
    if growth:
        rows = growth["rows"]
        keys = [(r["seed"], r["arm"], r["phase"]) for r in rows]
        expected = set(itertools.product([101, 103, 107],
                       ["recruit", "spare", "fixed", "cut", "shuffled"],
                       ["common", "conflict", "redundant"]))
        if len(keys) != len(expected) or set(keys) != expected:
            raise ValueError("Incomplete growth controls")
        results["growth"] = {}
        for arm, phase in sorted({k[1:] for k in keys}):
            group = [r for r in rows if (r["arm"], r["phase"]) == (arm, phase)]
            results["growth"][arm+"/"+phase] = {
                k: sum(r[k] for r in group) for k in ("contacts", "correct", "total", "bytes", "cutCorrect")}
    if exchange:
        from .lesson_exchange_check import check
        summary, intervals, passed = check(exchange)
        if summary != exchange["summary"] or intervals != exchange["intervals"]:
            raise ValueError("Inconsistent exchange scores")
        results["school"] = dict(summary=summary, intervals=intervals,
                                 distinct=exchange["schedulesDistinct"],
                                 passed=passed)
    return results


def questions(results, challenges, probes):
    from .hive_school import SEEDS
    q = {}

    def add(name, pair, question, evidence, children=()):
        q[name] = dict(pair=pair, question=question, evidence=evidence, children=list(children))

    add("root", "Oppenheimer / BrownianMotion", GOAL, "No automatic qualification",
        ["delivery", "instruction", "consolidation"])
    add("delivery", "Cajal / Einstein", "Did the room deliver the experience?",
        challenges["grip"]["status"], ["sensing"])
    trace = results.get("trace", {})
    gates = [("exposed", "Check physical exposure"), ("sensorChanged", "Check sensory ports"),
             ("memoryChanged", "Check the sleep boundary"), ("movementChanged", "Check the receiver"),
             ("cutMatched", "Check for an uncut path"), ("restartMatched", "Check persistence")]
    next_test = next((msg for key, msg in gates if trace.get(key) != len(SEEDS)),
                     "Separate trail memory from the remaining changed fields")
    add("sensing", "Cajal / Einstein", next_test, trace or "Missing frozen fork")
    add("instruction", "Chomsky / Turing", "Which simpler room separates explanations?",
        [p[-1]["status"] for p in probes], ["exchange"])
    school = results.get("school")
    add("exchange", "Chomsky / Turing",
        "Replicate the advantage independently" if school and school["passed"] else
        "Can personalized practice beat an exchanged schedule?",
        school or "Missing exchanged control")
    add("consolidation", "Mendel / Mozart", "Do replay counts preserve the effect?",
        challenges["replay"]["status"], ["growth", "drawing"])
    add("growth", "Mendel / Mozart", "Does reclaiming contacts preserve old skills across scenes?",
        results.get("growth", {}).get("recruit/redundant", "Missing growth comparison"))
    add("drawing", "Escher / DaVinci", "Can the description preserve the measured counts?",
        "Compare parsed marks with measurements")
    if school and not school["deliveries"]:
        q["exchange"]["children"].append("diagnosis")
        add("diagnosis", "Chomsky / Turing",
            "Can frozen diagnostic forks change actual practice within the same budget?",
            challenges["teaching"]["status"])
    if trace.get("movementChanged") and "passive" in results:
        q["sensing"]["children"].append("drift")
        drift = results["passive"]
        add("drift", "Mendel / Mozart",
            "Which non-inertial signal changes escape?" if
            drift["shifted"]["first"] and not drift["allImu"]["first"] else
            "Is passive history sufficient on another surface?", drift)
    if "address" in results:
        q["growth"]["children"].append("index")
        add("index", "Cajal / Einstein",
            "Can a later wave on the original mesh supply the missing address?",
            results["address"])
    return q



def report(folder, verify=False):
    from .hive_school import SEEDS
    folder = Path(folder)
    path = folder / "evidence.json"
    if not verify:
        folder.mkdir(parents=True, exist_ok=False)
    digests = {}

    def read(name):
        src = ROOT/name
        data = src.read_bytes().replace(b"\r\n", b"\n")
        digests[name] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    school = read(SCHOOL)
    challenges = archives(school, read(EXPOSURE), read(NIGHT))
    probes = [investigate(f["rows"]) for f in school["forks"]]
    exchange = read(TEACH)
    results = assess(read(TRACE), read(GROW), exchange)
    translation = [dict(cause=r["cause"], practice=r["practice"],
                        sequence=",".join(map(str, r["original"]))) for r in exchange["challenge"]]
    challenges["teaching"] = challenge(translation, ["sequence"], "practice", "cause")
    results["school"]["deliveries"] = sum(
        lesson["choice"]["reason"] == "practice diagnosed cause"
        for pupil in exchange["schools"] if pupil["arm"] == "adaptive"
        for lesson in pupil["lessons"])
    passive = read("frankenbolt-aurora/lesson-passive.json")["rows"]
    if ([r["seed"] for r in passive] != list(SEEDS) or
            any(r[k]["effort"] for r in passive for k in ("original", "shifted"))):
        raise ValueError("Invalid passive practice")
    results["passive"] = {key: {metric: sum(
        r["corners"][key][metric] != r["corners"]["original"][metric]
        for r in passive) for metric in ("hash", "first")}
        for key in ("shifted", "tick1", "allImu")}
    address = read("genesis/lesson-address.json")
    if [r["seed"] for r in address] != [101, 103, 107]:
        raise ValueError("Missing address challenge")
    results["address"] = {mapping: [r["correct"] for pupil in address
        for r in pupil["scores"] if r["mapping"] == mapping and r["phase"] == "conflict"]
        for mapping in ("identity", "stable", "examOnly")}
    q = questions(results, challenges, probes)
    entries = catalog()
    dictionary = {query: [e.name for e in search(entries, query) if e.kind == "guide"]
                  for query in ("what distinction was lost", "aurora grip exposure",
                                "genesis replay addresses", "hive lesson choices")}
    packets = {}
    for term, name in (("hive_school", "instruction"), ("lesson_trace", "sensing"),
                       ("lesson_growth", "growth"), ("lesson_exchange", "exchange")):
        hits = search(entries, term)
        if hits:
            packet = bind(entries, hits[0].name, "organizational", q[name]["question"])
            packets[name] = {k: packet[k] for k in ("operation", "request", "limits")}
    evidence = dict(goal=GOAL, sources=digests, probes=probes, challenges=challenges,
                    dream=dream(school["forks"]), results=results, questions=q, routes=packets, dictionary=dictionary)
    database = folder / "needs.sqlite3"
    if verify:
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            graph = []
            for row in needs.overview(db):
                name = row["operation"]
                saved = needs.history(db, row["id"])[-1]["data"]["observation"]
                if saved != dict(goal=GOAL, operation=name, **q[name]):
                    raise ValueError("Needs memory diverged")
                graph.append(dict(operation=name, blocked=row["blocked"]))
        evidence["graph"] = graph
        if json.loads(path.read_bytes()) != evidence:
            raise ValueError("Replay diverged")
    else:
        with needs.database(database) as db:
            evidence["graph"] = record(db, GOAL, q)
        path.write_text(json.dumps(evidence, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps(dict(replayed=verify, evidence=str(path), needs=len(q),
                          terminal=[p[-1]["status"] for p in probes],
                          dream=evidence["dream"]["correct"], tests=list(results),
                          next=q["sensing"]["question"]), indent=2))
    return evidence
