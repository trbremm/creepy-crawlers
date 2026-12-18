"""Translate a bounded, reviewed relationship text into an experimental Voice genome."""
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess

from mendel import genesis
from .catalog import ROOT

SEEDS = (127, 131, 137)
TERM = r"[\w-]+(?: [\w-]+){0,11}"
FACT = re.compile(rf"an? ({TERM}) is a kind of ({TERM})\.", re.I)


def digest(text):
    """Treat all input as data. Return source locations, never executable instructions."""
    if len(text) > 65536:
        raise ValueError("This reader accepts at most 65536 characters")
    facts, skipped = {}, []
    for line, raw in enumerate(text.splitlines(), 1):
        normalized = " ".join(raw.casefold().replace("_", " ").split())
        if not normalized:
            continue
        match = FACT.fullmatch(normalized)
        if not match or normalized.count(" is a kind of ") != 1:
            skipped.append(line)
            continue
        child, parent = match.groups()
        facts.setdefault((child, parent), []).append(line)
    parents = {}
    for child, parent in facts:
        parents.setdefault(child, []).append(parent)
    conflict = sorted(k for k, v in parents.items() if len(v) > 1)
    groups = {}
    for child, parent in sorted(facts):
        groups.setdefault(parent, []).append(child)
    overlap = set(groups).intersection(parents)
    ready = not conflict and not overlap and sorted(map(len, groups.values())) == [6]*4
    return dict(groups=dict(sorted(groups.items())), conflicts=conflict,
                nested=sorted(overlap), skipped=skipped, ready=ready,
                facts=[dict(child=c, parent=p, lines=lines) for (c,p), lines in sorted(facts.items())],
                sha256=hashlib.sha256(text.replace("\r\n","\n").encode()).hexdigest())


def food(source):
    if source == "wordnet":
        data = json.loads((ROOT/"genesis/slice.json").read_bytes())
        return "".join(f"A {m['lemma']} is a kind of {f['parent']['lemma']}.\n"
                       for f in data["families"] for m in f["members"])
    return (ROOT/"pandora/meal.txt" if source == "shelf" else Path(source)).read_text(
        encoding="utf-8-sig")


def run(mesh, jobs):
    paths = ["pandora/eat.mjs", "volumes/genesis.mjs", "volumes/voice.mjs"]
    out = subprocess.check_output(
        ["node", "--permission", *["--allow-fs-read="+p for p in paths], paths[0]],
        input=json.dumps(dict(mesh=mesh, jobs=jobs), allow_nan=False).encode(),
        cwd=ROOT, timeout=60)
    return json.loads(out)


def grow(groups, seed):
    if len(groups) != 4 or any(len(v) != 6 for v in groups.values()):
        raise ValueError("Mendel requires four families of six")
    rng = random.Random(seed)
    ports = rng.sample(range(24), 24)
    hubs = rng.sample(range(50, 75), 4)
    contacts = [None]*24
    decoder = {}
    teachers, exam, family = [], [], {}
    for i, children in enumerate(groups.values()):
        for j, child in enumerate(rng.sample(children, 6)):
            port = ports[6*i+j]
            contacts[port] = hubs[i]
            decoder[child] = port
            family[port] = i
            (teachers if j == 0 else exam).append(port)
    rng.shuffle(exam)
    rng.shuffle(teachers)
    labels = rng.sample([0, 0, 1, 1], 4)
    scrambled = contacts.copy()
    for port, donor in zip(exam, rng.sample(exam, len(exam))):
        scrambled[port] = contacts[donor]
    worlds = []
    for reverse in (0, 1):
        def answer(p):
            return labels[family[p]] ^ reverse
        worlds.append(dict(practice=[[p, [1-answer(p), answer(p)]] for p in teachers],
                           expected=[3*answer(p) for p in exam]))
    results = {}
    for mode, links in (("intact", contacts), ("scrambled", scrambled)):
        card = genesis.write(links)
        mesh = genesis.grow(card)
        if genesis.audit(card, mesh) != links:
            raise ValueError("Mendel audit failed")
        jobs = [dict(practice=w["practice"] if arm != "cold" else [], exam=exam,
                     cut=arm == "cut") for arm in ("intact", "cut", "cold") for w in worlds]
        if mode == "scrambled":
            jobs = jobs[:2]
        learned = run(mesh, jobs)
        restart = run(mesh, [dict(job, practice=[], initial=result["state"])
                             for job, result in zip(jobs, learned, strict=True)])
        if learned != restart:
            raise ValueError("Cold restart diverged")
        for i, result in enumerate(learned):
            key = (mode, "cut", "cold")[i//2]
            expected = worlds[i%2]["expected"]
            actual = result["answers"]
            if len(actual) != len(expected):
                raise ValueError("Incomplete exam")
            results.setdefault(key, []).append(dict(answers=actual,
                correct=sum(a == b for a,b in zip(actual, expected)), silent=actual.count(None)))
            if i < 2:
                table = {links[p]: 3*retina[1] for p, retina in worlds[i]["practice"]}
                results[key][-1]["graph"] = [table[links[p]] for p in exam]
    return dict(seed=seed, ports=decoder, genome=genesis.write(contacts),
                scrambled=scrambled, exam=exam, worlds=worlds, results=results, restart=True)


def exchange(text, trial):
    """Edit two statements, holding the sense addresses and the pupil's experience fixed."""
    ports = trial["ports"]
    exam = trial["exam"]
    expected = trial["worlds"][0]["expected"]
    other = next(i for i, x in enumerate(expected) if x != expected[0])
    selected = [exam[0], exam[other]]
    facts = digest(text)["facts"]
    pair = [next(f for f in facts if ports[f["child"]] == cue) for cue in selected]
    lines = text.splitlines()
    for current, donor in zip(pair, reversed(pair)):
        for number in current["lines"]:
            lines[number-1] = f"A {current['child']} is a kind of {donor['parent']}."
    changed = digest("\n".join(lines))
    if not changed["ready"]:
        raise ValueError("Invalid exchange")
    before = trial["genome"]["contacts"]
    hubs = {f["parent"]: before[ports[f["child"]]] for f in facts}
    links = [None]*24
    for fact in changed["facts"]:
        links[ports[fact["child"]]] = hubs[fact["parent"]]
    card = genesis.write(links)
    mesh = genesis.grow(card)
    if genesis.audit(card, mesh) != links:
        raise ValueError("Exchange failed audit")
    fresh = run(mesh, [dict(practice=w["practice"], exam=exam, cut=False)
                       for w in trial["worlds"]])
    edits = [[p for p, a, b in zip(exam, old["answers"], new["answers"], strict=True)
              if a != b] for old, new in zip(trial["results"]["intact"], fresh, strict=True)]
    return dict(selected=selected, changed=edits, changedGenome=links,
                editedTerms=[f["child"] for f in pair])


def meal(source, out=None, inspect=False):
    text = food(source)
    reading = digest(text)
    print(json.dumps({k: reading[k] for k in ("ready", "skipped", "conflicts", "nested")} |
                     {"relations": len(reading["facts"])}))
    if inspect:
        report = reading
        if not out:
            print(json.dumps(reading["groups"], ensure_ascii=True))
        else:
            with Path(out).open("x", encoding="utf-8") as f:
                print(json.dumps(reading, indent=1), file=f)
        return report
    if not reading["ready"]:
        raise ValueError("Need four disjoint families of six. No genome written.")
    trials = [grow(reading["groups"], seed) for seed in SEEDS]
    for trial in trials:
        trial["exchange"] = exchange(text, trial)
    scores = {key: sum(w["correct"] for t in trials for w in t["results"][key])
              for key in trials[0]["results"]}
    scores["graph"] = sum(a == b for t in trials for r,w in zip(
        t["results"]["intact"], t["worlds"]) for a,b in zip(r["graph"], w["expected"]))
    report = dict(reading=reading, trials=trials, scores=scores, total=len(trials)*40)
    print(json.dumps(dict(correct=scores, total=report["total"])))
    if out:
        with Path(out).open("x", encoding="utf-8") as f:
            print(json.dumps(report, indent=1, allow_nan=False), file=f)
    return report
