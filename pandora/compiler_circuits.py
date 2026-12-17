"""Compare two pinned offline tools without importing either working tree."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

LANG = "cb4ea024cdff4f97bd8fa44d40340f05938a1968"
GATES = "cff656855eb0db14c5ec493bb8b94429e1bee628"


def execute(ir, env, circuits, flip=False):
    regs = []
    for op, kind, *args in ir["code"]:
        if op == "read":
            value = env[args[0]]
        elif op == "const":
            value = args[0]
        elif op == "!":
            value = circuits["same"](regs[args[0]], False)
        else:
            a, b = (regs[i] for i in args)
            if op == "->":
                if flip:
                    a, b = b, a
                value = circuits["any"](circuits["same"](a, False), b)
            else:
                eq = "same" if ir["code"][args[0]][1] == "bool" else "equal"
                value = circuits[{"&": "every", "|": "any", "==": eq}[op]](a, b)
        if type(value) is not {"int": int, "bool": bool}[kind]:
            raise ValueError("Input type mismatch")
        regs.append(value)
    return regs[ir["result"]]


def check():
    from chomsky import language as lang
    from methods import substrate
    gene = substrate.load()
    circuits = {k: substrate.compile_expr(v) for k, v in gene["circuits"].items()}
    sources = []
    for x, y in product(("&", "|", "==", "->"), repeat=2):
        sources.extend([f"(a {x} b) {y} c", f"a {x} (b {y} c)"])
    sources.extend(["a | b & c", "a -> b -> c", "let x = !a in x -> b",
                    "let x = a in let x = !x in x == b", "a == true",
                    "0 == 0", "1 == 2", "2 == 1", "let x = 17 in x == 17"])
    rows = []
    for src in sources:
        tokens = lang.lex(src)
        tree = lang.LANG.parse([t[0] for t in tokens])["tree"]
        ir = lang.lower(tree, tokens)
        expected, actual, swapped = [], [], []
        for bits in product((False, True), repeat=len(ir["inputs"])):
            env = dict(zip(ir["inputs"], bits))
            expected.append(lang.execute(ir, env))
            actual.append(execute(ir, env, circuits))
            swapped.append(execute(ir, env, circuits, flip=True))
        assert expected == actual
        rows.append(dict(source=src, inputs=ir["inputs"], truth=actual,
                         mutant_errors=sum(a != b for a,b in zip(actual, swapped))))
    assert sum(r["mutant_errors"] for r in rows) > 0
    return dict(language=LANG, substrate=GATES, enabled=gene["enabled"], rows=rows)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as root:
        for rev, prefix, names in [(LANG, "", ["chomsky/grammar.py", "chomsky/language.py"]),
                                   (GATES, "library/", ["methods/primitive.py", "methods/substrate.py",
                                                        "methods/substrates/trace.json"])]:
            for name in names:
                out = Path(root) / name
                out.parent.mkdir(parents=True, exist_ok=True)
                (Path(root) / name.split("/")[0] / "__init__.py").touch()
                out.write_bytes(subprocess.check_output(["git", "show", f"{rev}:{prefix}{name}"]))
        sys.path.insert(0, root)
        result = check()
    rows = result["rows"]
    print(len(rows), sum(len(r["truth"]) for r in rows), sum(r["mutant_errors"] for r in rows))
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=1)+"\n", encoding="utf8")
