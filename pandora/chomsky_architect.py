"""Retrospective school on the hive's recorded selector exchanges."""
from pathlib import Path
import json

from chomsky import architect as arch
from chomsky.grammar import Grammar
from mendel import chomsky
from .chomsky_school import ROOT, SEEDS, digest, instrument, lessons, worker, matches

GOAL = "Do it"
BASE = ROOT / "agent_shelf/communication"
OUTPUT = ROOT / "chomsky/architecture"


def archive():
    def read(path):
        return [json.loads(s) for s in (BASE/path).read_text(encoding="utf8").splitlines()]

    def body(r):
        return r["params"]["prompt"].split("\n", 1)[1]

    calls = {r["id"]: body(r) for r in read("plastic_pilot/school/calls.jsonl") if r["role"] == "probe"}
    panels = {k: [] for k in ("fit", "contrast", "transfer", "siblings")}
    for row in read("plastic_pilot/school/scores.jsonl"):
        # A and C interleave attempted answers or prose. Restart duplicates a panel.
        if row["arm"] in ("A", "C") or row["stage"] == "restart":
            continue
        name = "transfer" if row["stage"] == "transfer" else "fit"
        panels[name].append((calls[row["call"]], int(row["expected"])))
    # Replay the original call order. Use the experiment condition, never a
    # model's recorded answer, as the independent label for each sibling.
    probes = [r for r in read("sibling_pilot/calls.jsonl") if r["role"] == "probe"]
    reads = json.loads((BASE/"sibling_pilot/reads.json").read_bytes())
    cursor = 0
    for label, answers in reads.items():
        side = int(label[-1]) ^ int(label.startswith("child"))
        for answer in answers:
            row = probes[cursor]
            cursor += 1
            if row["text"] != answer:
                raise ValueError("Sibling ordering changed")
            text = body(row)
            question = text.splitlines()[-1].split()
            digit = int(question[2+side].split("=")[1])
            name = "contrast" if row["id"] == 35 else "siblings"
            panels[name].append((text, digit))
    if cursor != len(probes) or len(panels["contrast"]) != 1:
        raise ValueError("Archive changed")
    fit = {t for name in ("fit", "contrast") for t, _ in panels[name]}
    if any(t in fit for name in ("transfer", "siblings") for t, _ in panels[name]):
        raise ValueError("Repeated training exchange")
    return panels


def parse(board, saved, rules, texts):
    grammar = Grammar(rules)
    if any(len(text)>4096 for text in texts):
        raise ValueError("Use up to 4096 characters per exchange")
    scans = [arch.scan(text, rules) for text in texts]
    if any(len(classes)>256 for _,classes in scans):
        raise ValueError("Use up to 256 tokens per exchange")
    inputs = [[grammar.tokens.index(t) for t in classes] for _, classes in scans]
    job = dict(saved=saved, tool=instrument(grammar), exam=inputs)
    result, = worker(board, [job])
    frames = []
    for (words, classes), row in zip(scans, result["results"], strict=True):
        if not row["ok"]:
            raise ValueError(f"Rejected selector at token {row['at']}")
        if row["tree"] != grammar.parse(classes).get("tree"):
            raise ValueError("Live parser disagrees with induced grammar")
        frames.append(arch.lower(row["tree"], words, rules))
    return frames


def competition(records):
    # All available credits are negative, encouraging the initial near-zero
    # contacts to try unused arms. A correct answer earns one, an error costs
    # three, abstaining scores zero. The wire charge is relative to the source.
    grades = [arch.measure(records, rule) for rule in arch.candidates()]
    return grades, dict(rounds=400, rewards=[(r["utility"]-1.1)/5 for r in grades])


def school(seed, panels, rules):
    gene = chomsky.write(seed)
    board = chomsky.grow(gene)
    grammar = Grammar(rules)
    practice = lessons(seed, grammar)
    mid = len(practice)//2
    whole, half = worker(board, [dict(lessons=t) for t in (practice, practice[:mid])])
    rest, = worker(board, [dict(lessons=practice[mid:], saved=half["state"])])
    if whole["state"] != rest["state"] or whole["choices"][mid:] != rest["choices"]:
        raise ValueError("Parser restart drift")

    def records(name, checkpoint):
        pairs = panels[name]
        frames = parse(board, checkpoint, rules, [text for text,_ in pairs])
        return [(frame, *pair) for frame, pair in zip(frames, pairs, strict=True)]

    fit = records("fit", whole["state"])
    contrast = records("contrast", whole["state"])
    before, initial = competition(fit)
    grades, calibrated = competition(fit+contrast)
    jobs = [dict(saved=whole["state"], auction=a) for a in (initial, calibrated)]
    uncalibrated, pupil = worker(board, jobs)
    restored, = worker(board, [dict(saved=pupil["state"], auction=dict(rounds=0))])
    choice = pupil["choice"]
    if choice != restored["choice"] or choice >= len(grades) or restored["state"] != pupil["state"]:
        raise ValueError("Unstable proposal")
    rule = arch.candidates()[choice]
    evaluation = {}
    for name in ("transfer", "siblings"):
        rows = records(name, pupil["state"])
        evaluation[name] = dict(live=arch.audit(rows, rule),
                                oldest=arch.measure(rows, dict(rule, latest=False)),
                                drop_context=arch.measure(rows, dict(rule, mask=2)))
    return dict(genome=gene, checkpoint=pupil["state"], restart=mid, board=digest(board),
                training=digest(whole["choices"]), bids=pupil["bids"], scores=grades,
                before=before, first_choice=uncalibrated["choice"], choice=choice,
                rule=rule, panels=evaluation)


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Different architecture request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name+".json")
        if replay:
            if not matches(json.loads(path.read_bytes()), json.loads(json.dumps(data))):
                raise ValueError("Replay mismatch "+name)
        else:
            path.write_text(json.dumps(data, allow_nan=False)+"\n", encoding="utf8")

    panels = archive()
    rules = arch.infer([text for text,_ in panels["fit"]])
    record("request", dict(operation="pandora/chomsky_architect.py", request=request,
                           context="Infer a grammar, diagnose ambiguity and propose a shorter hive protocol",
                           body="Lab", seeds=SEEDS, hardware=False, corpus=digest(panels)))
    record("genome", chomsky.write())
    record("grammar", rules)
    scores = {}
    for seed in SEEDS:
        result = school(seed, panels, rules)
        record(str(seed), result)
        scores[str(seed)] = dict(choice=result["choice"], rule=result["rule"],
                                 panels=result["panels"])
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)


def bench(opts):
    if opts.compare and not opts.file:
        raise ValueError("--compare needs --file")
    if getattr(opts, "wire", None) is not None:
        program = arch.unpack(opts.wire)
        return dict(address=program[1], inputs=program[2], answer=arch.evaluate(program))
    rules = json.loads((OUTPUT/"grammar.json").read_bytes())
    pupil = json.loads((OUTPUT/f"{opts.seed}.json").read_bytes())
    board = chomsky.grow(chomsky.write(opts.seed))
    if digest(board) != pupil["board"]:
        raise ValueError("Different pupil")
    saved = pupil["checkpoint"]
    choice, = worker(board, [dict(saved=saved, auction=dict(rounds=0))])
    if choice["choice"] != pupil["choice"] or choice["state"] != saved:
        raise ValueError("Proposal drift")
    rule = arch.candidates()[choice["choice"]]
    report = dict(grammar=rules, proposal=rule)
    expected = None
    if opts.file:
        texts = [Path(path).read_text(encoding="utf8").rstrip("\r\n")
                 for path in (opts.file, opts.compare) if path]
    elif opts.demo == "collision":
        witness = pupil["panels"]["siblings"]["live"]["witness"]
        texts = [witness["left"], witness["right"]]
    elif opts.demo == "reversal":
        texts = [archive()["contrast"][0][0]]
    elif opts.demo:
        records = archive()["transfer"]
        frames = parse(board, saved, rules, [t for t,_ in records])
        for frame, (text,label) in zip(frames, records, strict=True):
            answer = arch.evaluate(arch.apply(frame, rule))
            if (answer is None if opts.demo=="missing" else answer is not None and answer!=label):
                texts, expected = [text], label
                break
        else:
            raise ValueError("No matching case")
    else:
        report["panels"] = {k: {n:v for n,v in arm["live"].items() if n!="witness"}
                            for k,arm in pupil["panels"].items()}
        return report
    frames = parse(board, saved, rules, texts)
    results, functions = [], []
    for frame, text in zip(frames, texts, strict=True):
        program = arch.apply(frame, rule)
        wire = arch.encode(program)
        restored = arch.decode(wire)
        if restored != program:
            raise ValueError("Round trip failed")
        short = arch.pack(restored)
        if arch.unpack(short) != restored:
            raise ValueError("Text wire drift")
        functions.append(arch.semantics(restored))
        row = dict(source=text, compact=wire, wire=short, wire_bytes=len(short.encode()),
                   original_bytes=len(text.encode()),
                   compact_bytes=len(wire.encode()), answer=arch.evaluate(restored),
                   oldest=arch.evaluate(arch.apply(frame, dict(rule, latest=False))))
        if row["answer"] is None:
            row["ask"] = " ".join(frame[1])+" X=1 Y=2 ->"
        results.append(row)
    report["messages"] = results
    if expected is not None:
        report["archive_expected"] = expected
    if len(functions) == 2:
        report["equivalent_for_current_addresses"] = functions[0] == functions[1]
        for pair, a, b in zip(arch.DOMAIN, *functions, strict=True):
            if a != b:
                report["counterexample"] = dict(inputs=pair, answers=[a,b])
                break
    return report


def wire_report(seed=11):
    """Measure the extra text serialization after protocol selection."""
    rules = json.loads((OUTPUT/"grammar.json").read_bytes())
    pupil = json.loads((OUTPUT/f"{seed}.json").read_bytes())
    board = chomsky.grow(chomsky.write(seed))
    results = {}
    for name, pairs in archive().items():
        frames = parse(board, pupil["checkpoint"], rules, [text for text,_ in pairs])
        sizes = []
        for frame, (text, _) in zip(frames, pairs, strict=True):
            program = arch.apply(frame, pupil["rule"])
            wire = arch.pack(program)
            if arch.unpack(wire) != program:
                raise ValueError("Text wire drift")
            sizes.append([len(t.encode()) for t in (text, arch.encode(program), wire)])
        results[name] = dict(zip(("source", "json", "text"), map(sum,zip(*sizes))))
    return results


if __name__ == "__main__":
    print(json.dumps(wire_report(), indent=2))
