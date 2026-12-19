"""Ship a complete set of validated experiments to Argiope without deploying."""
from hashlib import sha256
import json
from pathlib import Path

from mendel.experiment import ROOT, draft, load, require, string, validate


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def seed(source, title, root=ROOT):
    source = Path(source).resolve().relative_to(root.resolve()).as_posix()
    key = Path(source).parent.name + "-" + Path(source).stem
    g = validate(draft(key, title, source), key, root)
    folder = root / "experiments"
    folder.mkdir(exist_ok=True)
    path = folder / (key+".json")
    with path.open("x", encoding="utf8", newline="\n") as f:
        f.write(encode(g))
    return path


def digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def deliver(root=ROOT):
    from argiope import render
    from bodygen import davinci
    from escher import illustrate
    style = load(root / "argiope/genome.json")
    require(set(style) == {"version","layout","title","intro","play","lab","library","record","parts"}
            and style["layout"] in ("evidence-first", "mechanism-first")
            and type(style["version"]) is int and style["version"] == 1 and all(string(v) for k,v in style.items() if k != "version"),
            "invalid Argiope genome")
    docs = root / "docs"
    genes, lessons = {}, {}
    for path in sorted((root / "experiments").glob("*.json")):
        try:
            g = validate(load(path), path.stem, root, lessons=lessons)
        except ValueError as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
        require(g["instrument"] != "site", "site studies are generated from registered page genomes")
        if g["phase"] == "ship":
            genes[path.stem] = g
    from argiope.site import collection, directory, public_route
    from argiope.inspector import inspect_studies
    from argiope.retrofit import adapt
    from docs.tools.site import built_landing, built_pages_js
    reg, files, records = collection(root, digest)
    pages = {p["path"]: p for p in reg["pages"]}
    adapted = adapt(root, records)
    require(not genes.keys() & adapted.keys(), "two studies own the same id")
    genes.update(adapted)
    for g in genes.values():
        require(set(g["related"]) <= genes.keys(), f"{g['id']}: dangling or draft relation")
    from librarian.relations import connect
    body = load(root/"argiope/research-body.json")
    links = connect(genes, body)
    reviews = inspect_studies(root, genes)
    by_id = {r["id"]:r for r in records}
    for key in adapted:
        record = by_id[key]
        record["study"] = key
        for route in record["routes"]:
            pages[route["path"]]["lab"] = render.paths(adapted[key])[1]

    def add(path, title, **attrs):
        require(path not in pages, "page already owned: " + path)
        row = dict(path=path, title=title, generator="argiope", **attrs)
        pages[path] = row
        reg["pages"].append(row)

    add("argiope/", style["title"], rank="card", level="method",
        card="style/cards/argiope.svg", blurb=style["intro"])
    files["argiope/index.html"] = render.library(genes, style, docs, directory(records))
    # Both addresses use the same validated studies. Pages mounts the root
    # under the repository name, so keep every URL relative to its document.
    marker = "<!-- ag:library -->"
    require(files["index.html"].count(marker) == 1, "missing or duplicate home library slot")
    home = render.library_body(genes, style, docs, directory(records, prefix=""), prefix="")
    files["index.html"] = files["index.html"].replace(marker, marker + home + "<!-- /ag:library -->")
    catalogue = []
    for key, g in genes.items():
        toy, lab = render.paths(g)
        deps = list(g["sources"])
        if g["instrument"] == "highlife":
            deps.append("docs/argiope/highlife-lab.js")
        shared = g["instrument"] == "record" and key in render.bench.LIVE
        scripts = () if key in adapted or shared else render.SCRIPTS[g["instrument"]]
        if g["instrument"] == "highlife":
            scripts = dict.fromkeys([*scripts, *render.BRAIN_FILES])
        if key in ("escher-paper","escher-mosaic","escher-wings","causal-dream"):
            scripts = ["style/pyro.js"]
        if key == "wing-modes":
            scripts = ["style/pyro.js","argiope/wing-modes.js"]
        for script in scripts:
            source = render.BRAIN_FILES.get(script, "docs/"+script)
            deps.append(source)
            if script in render.BRAIN_FILES:
                files[script] = (root/source).read_text(encoding="utf8")
        receipt = dict(genome=g, play=toy, lab=lab, comparisons=links[key], sha256={s:digest(root/s) for s in deps})
        if key not in adapted:
            plan = davinci.plan(g)
            art = render.art_path(g)
            svg = illustrate.render(plan, g["graphics"]["alt"])
            files[art] = svg
            receipt["illustration"] = dict(path=art, plan=plan, layout="DaVinci", pen="Escher",
                                            sha256=sha256(svg.encode()).hexdigest())
            if key in lessons:
                receipt["illustration"]["examples"] = lessons[key]
        if key in adapted:
            record = by_id[key]
            receipt["instrument"] = dict(template=record["instrument_sha256"], scripts=record["sha256"],
                                         settings=record["initial"])
        if key in reviews:
            receipt['insight'] = reviews[key]
        catalogue.append(receipt)
        if shared:
            receipt["delivery"] = "shared instrument"
        elif toy != lab and key not in adapted:
            if key in render.LEGACY:
                pages[toy].update(title=g["title"], question=g["question"], blurb=g["observe"])
            else:
                if g["instrument"] == "highlife":
                    add(toy, g["title"], rank="feature", level="volume", question=g["question"],
                        card="style/cards/highlife.svg", blurb=g["observe"])
                else:
                    add(toy, g["title"], rank="sub", parent="argiope/")
            if g["instrument"] == "record":
                receipt["delivery"] = render.bench.TOOLS.get(key,"match")
                files[toy] = render.bench.draw(root, g, style)
            else:
                files[toy] = (render.research(g, style, genes, body) if g["instrument"] == "research"
                              else render.playground(g, style))
        add(lab, g["title"]+" · Lab", rank="sub", parent=public_route(by_id[key])["path"] if key in adapted else ("argiope/" if shared else toy))
        files[lab] = render.report(g, style, genes, receipt)
    for receipt in catalogue:
        require(receipt["play"] in files, f"missing playground {receipt['play']}")
    files["index.html"] = built_landing(reg, files["index.html"], docs)
    files["style/pages.js"] = built_pages_js(reg)
    files["pages.json"] = json.dumps(reg, ensure_ascii=False, indent=1) + "\n"
    for record in records:
        record["output_sha256"] = sha256(files[record["play"]].encode()).hexdigest()
    files["argiope/catalog.json"] = encode(dict(version=1, expression=style, experiments=catalogue, pages=records))
    if "journal/index.html" in files and "timeline/index.html" in files:
        from .dream_genome import PATH, compile_genome
        genome = compile_genome(files["journal/index.html"],
                                (docs/"timeline/cave.js").read_text(encoding="utf8"), genes.values(),
                                load(docs/PATH) if (docs/PATH).exists() else None)
        files[PATH] = encode(genome)
    return files


def ship(check=False, root=ROOT):
    docs = root / "docs"
    files = deliver(root)
    catalog = docs / "argiope/catalog.json"
    previous = {r["play"]:r["output_sha256"] for r in load(catalog).get("pages", [])} if catalog.exists() else {}
    art_root = docs/"argiope/illustrations"
    obsolete = [p.name for p in art_root.glob("*.svg") if "argiope/illustrations/"+p.name not in files]
    require(not obsolete, f"review obsolete illustrations before removal: {obsolete}")
    pending = []
    for rel, text in files.items():
        path = docs / rel
        require(path.resolve().is_relative_to(docs.resolve()), "invalid output path")
        old = path.read_text(encoding="utf8") if path.exists() else None
        if old != text:
            if old and rel.startswith("argiope/illustrations/"):
                require(old.startswith("<!-- Generated by Pandora artists -->"), "refusing to overwrite "+rel)
            if old and rel.startswith("argiope/") and rel.endswith(".html"):
                require("<!-- Generated by Argiope" in old, "refusing to overwrite "+rel)
            if old and rel in previous and not check:
                require(sha256(old.encode()).hexdigest() == previous[rel],
                        f"unshipped edits in {rel}. Review and capture before building")
            pending.append((path, text))
    unexpected = [p.name for p in (docs/"argiope").glob("*.html") if "argiope/"+p.name not in files]
    require(not unexpected, f"review obsolete Argiope pages before removal: {unexpected}")
    if check and pending:
        raise ValueError("stale delivery: " + ", ".join(p.name for p,_ in pending))
    for path, text in pending:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path == docs/"argiope/dream-genome.json":
            # A sleeping population may read this between two lessons.
            from tempfile import NamedTemporaryFile
            with NamedTemporaryFile("w", dir=path.parent, encoding="utf8",
                                    newline="\n", delete=False) as tmp:
                tmp.write(text)
            Path(tmp.name).replace(path)
        else:
            path.write_text(text, encoding="utf8", newline="\n")
    return len(files)


def instrument(path, root=ROOT):
    """Read the current instrument from source, even with no previous delivery."""
    from argiope.site import express
    owners = {v:k for k,v in load(root/"argiope/site.json")["instruments"].items()}
    key = owners[path]
    g = load(root/"experiments/site"/(key+".json"))
    layout = (root/"argiope/instruments"/(key+".tpl")).read_text(encoding="utf8")
    return express(g, path, layout)


def refresh_data(path, values, root=ROOT):
    """Update embedded measurements without reinstalling an obsolete HTML shell."""
    from mendel.page import MEASUREMENTS
    owners = {v:k for k,v in load(root/"argiope/site.json")["instruments"].items()}
    key = owners[path]
    source = root/"experiments/site"/(key+".json")
    g = load(source)
    require(set(values) == MEASUREMENTS[key].keys(), f"{path}: wrong measurements")
    for name, value in values.items():
        json.loads(value)
        if value != g["measurements"][name]:
            g["measurements"][name] = value.replace("<", r"\u003c")
    source.write_text(encode(g), encoding="utf8", newline="\n")
    return ship(root=root)


def write_pages(outputs, root=ROOT):
    """Ship one batch from a trusted experiment writer. Keys are site-relative URLs."""
    from argiope.capture import capture
    instruments = load(root/"argiope/site.json")["instruments"]
    owners = {path:key for key,path in instruments.items()}
    require(outputs and outputs.keys() <= owners.keys(), f"unregistered pages: {outputs.keys() - owners.keys()}")
    for path, html in outputs.items():
        key = owners[path]
        routes = load(root/"experiments/site"/(key+".json"))["routes"]
        capture(key, html, routes, root)
    return ship(root=root)


def command(opts):
    import subprocess
    import sys
    if opts.mode == "describe":
        from bodygen.brief import describe
        require(opts.source and not opts.title, "describe takes a caption or - for a JSON object on stdin")
        from mendel.experiment import unique
        requests = json.load(sys.stdin, object_pairs_hook=unique) if opts.source == "-" else {"card":opts.source}
        require(isinstance(requests, dict) and requests, "expected named captions")
        result = describe(ROOT, requests)
        print(encode(result))
        return int(bool(result["questions"]))
    if opts.mode == "inventory":
        from argiope.retrofit import inventory
        print(encode(inventory(ROOT)))
        return 0
    if opts.mode == "capture":
        from argiope.capture import capture
        key = opts.source
        instruments = load(ROOT/"argiope/site.json")["instruments"]
        require(key in instruments, "capture requires a registered site id")
        routes = load(ROOT/"experiments/site"/(key+".json"))["routes"]
        capture(key, (ROOT/"docs"/instruments[key]).read_text(encoding="utf8"), routes)
        return 0
    if opts.mode == "new":
        require(opts.source and opts.title, "new requires a log path and --title")
        print(seed(ROOT / opts.source, opts.title).relative_to(ROOT))
        return 0
    require(not opts.source and not opts.title, "build and check use the whole collection")
    tool = [sys.executable, "-X", "utf8", "docs/tools/site.py"]
    if opts.mode == "build":
        subprocess.run([*tool, "build"], cwd=ROOT, check=True)
    status = subprocess.call([*tool, "check"], cwd=ROOT)
    if opts.mode == "build":
        from .exchange import after_build
        after_build(status)
    return status
