"""Research file -> checked transition -> toy genome -> ordinary site products."""
from datetime import date
import ast
from pathlib import Path
import json
import re

from mendel import research
from mendel.compiler import Compiler
from .toy import ROOT, read


def research_compiler(grow):
    if not grow:
        return Compiler()
    from library.methods import measure
    from .hive import consult

    def probe(symbol, rows):
        evidence = measure(rows, goal=f"Explain the operation {symbol}", ask=consult, grow=True)
        print("Compiler measurement", symbol, json.dumps(evidence))
        return evidence

    return Compiler(consult, probe=probe)


def discover(folder, entry):
    candidates = []
    for path in sorted(folder.glob("*.py")):
        if path.is_symlink() or path.name.startswith("."):
            continue
        try:
            tree = ast.parse(read(path))
        except (ValueError, SyntaxError):
            continue
        if any(research.candidates(tree, entry)):
            candidates.append(path)
    if len(candidates) != 1:
        raise ValueError("Expected one simulation. Supply its .py path or --entry. Candidates: "
                         + ", ".join(p.name for p in candidates))
    return candidates[0]


def develop(path, grow, entry):
    from .hive import consult
    rel = path.relative_to(ROOT).as_posix()
    if path.suffix != ".py" or not path.is_file():
        raise ValueError("Expected a Python simulation source file")
    slug = "pulse-" + re.sub("[^a-z0-9]+", "-", rel[:-3].lower()).strip("-")
    folder = ROOT / "research-toys" / slug
    keys = ("research.genome.json", "toy.genome.json", "toy.json", "toy.js")
    if folder.resolve() != folder or any((folder / k).is_symlink() for k in keys):
        raise ValueError("Refusing redirected research output")
    target = folder / keys[1]
    previous = json.loads(read(target)) if target.is_file() else {}
    if folder.exists() and (not previous or previous.get("source") != rel):
        raise ValueError("Research output collision")
    if not grow and not previous:
        raise ValueError("First run with --grow --live to ask the hive")
    text = read(path)
    compiler = research_compiler(grow)
    gene = research.extract(text, entry or previous.get("function"), compiler=compiler)
    saved = folder / keys[0]
    if not grow and saved.exists():
        research.configure(gene, json.loads(read(saved)))
    paths = research.probe(gene)
    gene.update(source=rel, routes=paths)
    if grow:
        description = ast.get_docstring(ast.parse(text)) or path.stem
        choice = research.select(gene, paths, description[:450], consult)
        toy = dict(version="live-research-v1", source=rel, function=gene["function"],
                   digest=gene["digest"], slug=slug, date=previous.get("date", date.today().isoformat()), **choice)
    else:
        toy = previous
        if set(toy) != {"version", "source", "function", "digest", "slug", "date", "input", "output", "style"}:
            raise ValueError("Unexpected research toy fields")
        if toy.get("digest") != gene["digest"] or toy.get("slug") != slug:
            raise ValueError("Source changed. Inspect the change and repeat --grow --live")
    spec, renderer, data = research.express(gene, paths, toy, rel)
    def dump(obj):
        return json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    products = dict(zip((folder / k for k in keys), (dump(gene), dump(toy), dump(spec), renderer)))
    products.update(compiler.pending)
    return folder, spec, renderer, data, products


def compile_only(source, entry, grow):
    """Test a numeric operation independently of the player's feedback assumptions."""
    compiler = research_compiler(grow)
    if source:
        path = Path(source).resolve()
        path.relative_to(ROOT)
        if path.suffix != ".py":
            raise ValueError("Supply a Python source file")
        gene = research.extract(read(path), entry, compiler=compiler)
        print("Compiled", gene["function"], "at line", gene["line"])
        for dest, content in compiler.pending.items():
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("x", encoding="utf8", newline="\n") as out:
                out.write(content)
            print("Added", dest.name)
    else:
        if grow or entry:
            raise ValueError("Supply a source file with --grow or --entry")
        for path in sorted(compiler.shelf.glob("*.json")):
            symbol, n = path.stem.rsplit("-", 1)
            if n not in ("1", "2", "3"):
                raise ValueError(f"Unknown compiler rule arity in {path.name}")
            compiler.lower(symbol, ["0"] * int(n))
    for name, rule in compiler.rules.items():
        print(name, "passed", rule["counts"], "search and independent replay cases")
    return 0
