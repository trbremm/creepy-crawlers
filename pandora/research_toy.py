"""Research file -> checked transition -> toy genome -> ordinary site products."""
from datetime import date
import ast
import json
import re

from mendel import research
from .toy import ROOT, read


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
    gene = research.extract(text, entry or previous.get("function"))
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
    return folder, spec, renderer, data, products
