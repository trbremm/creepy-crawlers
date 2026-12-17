"""Issue 612. Run from the repo root with python -m pandora.chomsky_circuits."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from chomsky import language as lang
from mendel import chomsky
from . import chomsky_school as school

ADAPTER = "f79638e9382e8a933165c65d5cd29b69f41a99e6"
HELD = {(17, "("): "shift", (8, "&"): "reduce"}
NESTED = [
    f"!(p -> {left}) == (q | (!r == p))"
    for left in ["q", "(q)", "q & r", "(q & r)"]
] + [
    "let n = 23 in (n == 23) -> (!q | p)",
    "let z = (p | q) in let z = !z in (z & p) -> r",
    "((!p | q) -> !r) -> (p == (!q | r))",
    "((p & q) | (q & r)) == (q & (p | r))",
    "(!(!p) == (q -> r)) | (true & !false)",
    "let n = 42 in (n == 41) == (7 == 8)",
    "((p -> (q -> (r -> p))) & (!q | r))",
    "(" * 32 + "p -> !(!q | r)" + ")" * 32,
]
BAD = ["", "!(p | )", "p -> (q & )", "p & (q | r", "let z = (p | q) in",
       "p == q == r", "p -> -> r", "(p | !q))", "let z = in !q", "(!p q)"]


def blob(rev, path):
    return subprocess.check_output(["git", "show", f"{rev}:{path}"])


def pinned(root):
    # Only import fixed repo sources. The volume runs in a separate Node process.
    (root / "compiler_circuits.py").write_bytes(blob(ADAPTER, "pandora/compiler_circuits.py"))
    sys.path.insert(0, str(root))
    try:
        import compiler_circuits as adapter
        for path in ["methods/primitive.py", "methods/substrate.py", "methods/substrates/trace.json"]:
            out = root / path
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(blob(adapter.GATES, "library/" + path))
        (root / "methods/__init__.py").touch()
        from methods import substrate
        reference = adapter.check()
        if reference != json.loads(blob(ADAPTER, "pandora/compiler_circuits.json")):
            raise ValueError("Offline baseline drift")
        return adapter.execute, substrate.engine().ops, reference
    finally:
        sys.path.pop(0)


def train(seed, board):
    trials = [row for row in school.lessons(seed)
              if (row[0], lang.LANG.tokens[row[1]]) not in HELD]
    counts = Counter((s, t) for s, t, _ in trials)
    assert len(counts) == 448 and set(counts.values()) == {26}
    taught, = school.worker(board, [dict(lessons=trials)])
    hits = sum(a == row[2] for a, row in zip(taught["choices"][-448:], trials[-448:], strict=True))
    return taught["state"], hits


def cold_choices(board):
    """Diagnostic only. Frozen practice queries a cell without reaching it by parsing."""
    probes = [[s, lang.LANG.tokens.index(t), -1] for s, t in HELD]
    cold, = school.worker(board, [dict(lessons=probes, freeze=True)])
    return dict(zip(HELD.values(), cold["choices"], strict=True))


def score(source, result, execute, gates, baseline):
    tokens = lang.lex(source)
    ref = lang.LANG.parse([t[0] for t in tokens])
    trace = [[s, lang.LANG.tokens.index(t), a] for s, t, a in ref["steps"]]
    cells = sorted({HELD[s, t] for s, t, _ in ref["steps"] if (s, t) in HELD})
    row = dict(cells="+".join(cells) or "neither", trace=result["steps"] == trace)
    if not row["trace"]:
        for i, (expected, actual) in enumerate(zip(trace, result["steps"])):
            if expected != actual:
                s, t, a = ref["steps"][i]
                row.update(first=[i, s, t, a, actual[2]], outcome=result.get("reason", "accepted"))
                break
    if not ref["ok"]:
        row.update(at=ref["at"], rejected=not result["ok"] and result["reason"] == "reject"
                   and result["at"] == ref["at"])
        return row

    oracle = lang.lower(ref["tree"], tokens)
    envs = [dict(zip(oracle["inputs"], bits))
            for bits in product((False, True), repeat=len(oracle["inputs"]))]
    truth = [lang.execute(oracle, env) for env in envs]
    if baseline:
        assert baseline["truth"] == truth and baseline["inputs"] == oracle["inputs"]
    row.update(tree=result.get("tree") == ref["tree"], program=False, possible=len(truth),
               evaluated=0, correct=0, reversed_errors=0)
    if result["ok"]:
        try:
            ir = lang.lower(result["tree"], tokens)
        except ValueError as exc:
            row["lower_error"] = str(exc)
            return row
        row["program"] = ir == oracle
        values = [execute(ir, env, gates) for env in envs]
        flipped = [execute(ir, env, gates, flip=True) for env in envs]
        row.update(evaluated=len(values), correct=sum(x is y for x, y in zip(values, truth)),
                   reversed_errors=sum(x is not y for x, y in zip(flipped, truth)))
        if baseline and row["program"]:
            assert row["reversed_errors"] == baseline["mutant_errors"]
    return row


def run(root):
    execute, gates, reference = pinned(root)
    base = {r["source"]: r for r in reference.pop("rows")}
    assert len(base) == 41
    sources = [*base, *NESTED, *BAD]
    assert len(set(sources)) == len(sources)
    for seed in school.SEEDS:
        assert set(NESTED + BAD).isdisjoint(school.corpus(seed))
    exam = [school.encode(s) for s in sources]
    tool = school.instrument()
    assert set(tool) == {"edges", "end", "rules"}
    report = dict(adapter=ADAPTER, **reference, sources=sources, cold={}, pupils=[])
    for seed in school.SEEDS:
        board = chomsky.grow(chomsky.write(seed))
        saved = json.loads(Path(f"chomsky/school/{seed}.json").read_bytes())
        assert school.digest(board) == saved["board"]
        report["cold"][seed] = cold_choices(board)
        held, hits = train(seed, board)
        for arm, memory in [("full", saved["checkpoint"]), ("withheld", held)]:
            # One clean process per exam. Only token IDs, instrument, board and frozen weights.
            session, = school.worker(board, [dict(saved=memory, tool=tool, exam=exam)])
            results = session["results"]
            summary = {}
            failures = {}
            for i, (src, result) in enumerate(zip(sources, results, strict=True)):
                row = score(src, result, execute, gates, base.get(src))
                group = "baseline" if src in base else "nested" if src in NESTED else "malformed"
                assert ("rejected" in row) == (group == "malformed")
                key = group + "/" + row["cells"]
                counts = summary.setdefault(key, Counter())
                counts["cases"] += 1
                counts.update({k: int(v) for k, v in row.items()
                               if isinstance(v, int) and k != "at"})
                if not row["trace"] or not row.get("program", True) or row.get("correct") != row.get("possible"):
                    failures[i] = row
            report["pupils"].append(dict(seed=seed, arm=arm, last_pass=hits if arm == "withheld"
                                         else saved["curve"][-1], transcript=school.digest(results),
                                         summary=summary, failures=failures))
            print(seed, arm, len(failures), "cases with discrepancies", flush=True)
    return report


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        evidence = run(Path(folder))
    Path(__file__).with_suffix(".json").write_text(json.dumps(evidence, indent=1)+"\n", encoding="utf8")
