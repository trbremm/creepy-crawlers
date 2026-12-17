"""Pandora route for a learned parser driver and offline compiler instruments."""
import json
from pathlib import Path
import random
import subprocess

from chomsky.grammar import Grammar
from chomsky.language import LANG, RULES, lex, lower, execute, compare, syntax
from mendel import chomsky, cajal
from .cajal_school import ROOT, WORKER, SEEDS, digest

GOAL = "Do it. Grow Chomsky through Pandora with his own genome, volumetric brain and school, just like Mendel and Cajal. (there's lots of formal language analysis that he can use as tools without needing llms)"
CONTEXT = "I mean in a broader way, like how compilers do"
FILES = ["pandora/chomsky_school.mjs", "volumes/chomsky.mjs", "volumes/voice.mjs"]
EPOCHS = 26


def instrument(grammar=LANG):
    """Only unranked transitions and production shapes. No verdicts or FOLLOW sets."""
    symbols = grammar.tokens+grammar.nonterm
    return dict(end=grammar.tokens.index("$"),
                edges=[{str(symbols.index(k)): v for k, v in row.items()} for row in grammar.edges],
                rules=[[symbols.index(lhs), len(rhs)] for lhs, rhs in grammar.rules[1:]])


def worker(board, jobs):
    chomsky.say_back(board)
    script = WORKER.replace("pandora/cajal_school.mjs", FILES[0])
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES],
           "--input-type=module", "-e", script]
    out = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(
        dict(board=board, jobs=jobs)).encode()))
    if out["attempts"] or len(out["results"]) != len(jobs):
        raise ValueError("Invalid offline session")
    for job, result in zip(jobs, out["results"], strict=True):
        if "exam" in job and "saved" in job and result["state"] != job["saved"]:
            raise ValueError("Exam changed the pupil")
    return out["results"]


def lessons(seed, grammar=LANG):
    gene = chomsky.write(seed)
    if (len(grammar.states) > gene["capacity"] or len(grammar.tokens) > gene["alphabet"]
            or len(grammar.rules)+2 > gene["actions"]):
        raise ValueError("This pupil supports 32 states, 16 token kinds including $, and 16 productions")
    if grammar.conflicts:
        raise ValueError("Conflicting school grammar")
    rng = random.Random(seed+900)
    cells = [[state, i, row.get(t, 0)] for state, row in enumerate(grammar.actions)
             for i, t in enumerate(grammar.tokens)]
    trials = []
    for _ in range(EPOCHS):
        rng.shuffle(cells)
        trials.extend(cells)
    return trials


def corpus(seed):
    rng = random.Random(10000+seed)
    names = ["mendel.ready", "cajal.busy", "noise", "quiet", "x", "true", "false"]

    def expr(depth):
        if not depth:
            return rng.choice(names)
        kind = rng.randrange(6)
        if kind == 0:
            return "!("+expr(depth-1)+")"
        if kind == 1:
            return "(let x = "+expr(depth-1)+" in x | "+expr(depth-1)+")"
        return expr(depth-1)+rng.choice([" & ", " | ", " -> ", " == "])+expr(depth-1)

    valid = ["("*i+"mendel.ready"+")"*i for i in (1, 4, 12, 24, 48)]
    valid += ["let x = 7 in x == 7", "a -> b -> c", "let x = true in let x = !x in x"]
    while len(valid) < 128:
        source = expr(rng.randint(2, 4))
        if source in valid or len(source) > 400:
            continue
        tokens = lex(source)
        parsed = LANG.parse([t[0] for t in tokens])
        if parsed["ok"]:
            valid.append(source)
    invalid = []
    for i, source in enumerate(valid):
        invalid.append((source+" &", "("+source, source+" )", "let = "+source)[i % 4])
    return valid+invalid


def encode(source):
    return [LANG.tokens.index(t[0]) for t in lex(source)]


def assess(sources, runs):
    good = bad = exact = 0
    for source, result in zip(sources, runs, strict=True):
        ref = LANG.parse([t[0] for t in lex(source)])
        if ref["ok"]:
            good += result["ok"] and result["tree"] == ref["tree"]
        else:
            bad += not result["ok"] and result["at"] == ref["at"] and result["reason"] == "reject"
        exact += result["steps"] == [[i, LANG.tokens.index(t), a] for i,t,a in ref["steps"]]
    return dict(trees=good, rejections_at_offset=bad, exact_traces=exact,
                peak=max(r["peak"] for r in runs), transcript=digest(runs))


def school(seed):
    gene = chomsky.write(seed)
    board = chomsky.grow(gene)
    practice = lessons(seed)
    size = len(practice)//EPOCHS
    mid = len(practice)//2
    whole, half, frozen = worker(board, [dict(lessons=practice), dict(lessons=practice[:mid]),
                                         dict(lessons=practice, freeze=True)])
    rest, = worker(board, [dict(lessons=practice[mid:], saved=half["state"])])
    if whole["choices"][mid:] != rest["choices"] or whole["state"] != rest["state"]:
        raise ValueError("Learning changed across restart")
    sources = corpus(seed)
    exam = dict(tool=instrument(), exam=[encode(s) for s in sources], saved=whole["state"])
    scrambled = [[(i+1) % (len(LANG.tokens)-1) for i in row] for row in exam["exam"]]
    jobs = dict(live=exam, frozen=dict(exam, saved=frozen["state"]),
                erase=dict(exam, cut={"erase": True}), split=dict(exam, cut={"split": True}),
                permuted=dict(exam, exam=scrambled), restored=exam)
    results = dict(zip(jobs, worker(board, list(jobs.values())), strict=True))
    if results["live"] != results["restored"]:
        raise ValueError("Restored parse drift")
    return dict(genome=gene, board=digest(board), checkpoint=whole["state"], restart=mid,
                training=digest(whole["choices"]), corpus=digest(sources),
                curve=[sum(choice == cell[2] for choice, cell in zip(whole["choices"][i:i+size],
                        practice[i:i+size], strict=True)) for i in range(0,len(practice),size)],
                scores={k: assess(sources, r["results"]) for k,r in results.items()},
                examples=[dict(source=sources[i], **results["live"]["results"][i]) for i in (5,6,7,128)])


def matches(a, b):
    # Allow roundoff in continuous contacts only. Integer actions, grammar
    # indices and transcript digests must match exactly.
    if type(a) is not type(b):
        return False
    if isinstance(a, float):
        return abs(a-b) <= 1e-12
    if isinstance(a, list):
        return len(a) == len(b) and all(matches(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(matches(a[k], b[k]) for k in a)
    return a == b


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Different Chomsky request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name+".json")
        if replay:
            if not matches(json.loads(path.read_bytes()), json.loads(cajal.canonical(data))):
                raise ValueError("Replay mismatch in "+name)
        else:
            path.write_text(json.dumps(data, allow_nan=False)+"\n", encoding="utf8")

    record("request", dict(operation="pandora/chomsky_school.py", request=request,
                           clarification=CONTEXT, body="Lab", seeds=SEEDS, hardware=False, epochs=EPOCHS))
    record("genome", chomsky.write())
    record("grammar", RULES)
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


def parse_with_pupil(grammar, sequences, seed, custom=False):
    board = chomsky.grow(chomsky.write(seed))
    if custom:
        # Teach a fresh individual. End the teaching session before parsing.
        practice = lessons(seed, grammar)
        taught, = worker(board, [dict(lessons=practice)])
        saved = taught["state"]
    else:
        folder = ROOT / "chomsky/school"
        pupil = json.loads((folder / f"{seed}.json").read_bytes())
        if digest(board) != pupil["board"] or json.loads((folder/"grammar.json").read_bytes()) != RULES:
            raise ValueError("Pupil or grammar mismatch")
        saved = pupil["checkpoint"]
    if any(len(s) > 128 or "$" in s for s in sequences):
        raise ValueError("Use up to 128 tokens without the end marker")
    inputs = [[grammar.tokens.index(s) for s in sentence] for sentence in sequences]
    result, = worker(board, [dict(saved=saved, tool=instrument(grammar), exam=inputs)])
    return result["results"]


def bench(opts):
    custom = opts.grammar is not None
    grammar = Grammar(json.loads(Path(opts.grammar).read_bytes())) if custom else LANG
    if opts.analyze or grammar.conflicts or opts.source is None:
        report = grammar.report()
        if opts.trace:
            report["states_detail"] = [
                dict(state=i, transitions=grammar.edges[i],
                     actions={t: grammar.describe(a) for t, a in grammar.actions[i].items()})
                for i in range(len(grammar.states))]
        return report
    if custom and (opts.env is not None or opts.compare is not None):
        raise ValueError("Custom grammars provide syntax only")
    if opts.compare is not None and opts.env is not None:
        raise ValueError("Compare over all Boolean inputs or supply one environment")
    values, types = None, None
    if opts.env is not None:
        values = json.loads(opts.env)
        if not isinstance(values, dict) or any(type(v) not in (int, bool) for v in values.values()):
            raise ValueError("Bind names to Boolean or integer values")
        types = {k: "bool" if type(v) is bool else "int" for k,v in values.items()}
    texts = [opts.source] if opts.compare is None else [opts.source, opts.compare]
    words = [text.split() if custom else [t[0] for t in lex(text)] for text in texts]
    for seq in words:
        if len(seq) > 128 or any(s not in grammar.tokens or s == "$" for s in seq):
            raise ValueError("Use up to 128 recognized terminals without the end marker")
    parses = ([grammar.parse(seq) for seq in words] if opts.formal else
              parse_with_pupil(grammar, words, opts.seed, custom))
    output = dict(driver="formal SLR" if opts.formal else "live volume",
                  grammar=grammar.start, parses=[])
    if not opts.formal:
        output.update(seed=opts.seed, fresh_school=custom)
    for text, seq, parsed in zip(texts, words, parses, strict=True):
        row = dict(source=text, accepted=parsed["ok"])
        if opts.trace:
            row["trace"] = [[s, t if opts.formal else grammar.tokens[t], grammar.describe(a)]
                            for s,t,a in parsed["steps"]]
        output["parses"].append(row)
        if not parsed["ok"]:
            at = parsed["at"]
            state = parsed["steps"][-1][0]
            row.update(token_index=at, found=seq[at] if at < len(seq) else "$",
                       expected=sorted(grammar.actions[state]))
            if not custom:
                row["offset"] = lex(text)[at][2] if at < len(seq) else len(text)
        elif custom:
            row.update(tree=parsed["tree"], tokens=seq)
        else:
            tokens = lex(text)
            row["ir"] = lower(parsed["tree"], tokens, types)
            row["syntax"] = syntax(parsed["tree"], tokens)
            if opts.trace:
                row["tree"] = parsed["tree"]
            if values is not None:
                row["value"] = execute(row["ir"], values)
    if len(parses) == 2 and all(r["ok"] for r in parses):
        output["comparison"] = compare(*(r["ir"] for r in output["parses"]))
    return output
