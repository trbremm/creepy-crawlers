"""Build reviewed research recipes into the shared static site."""
from datetime import date
from calendar import month_name
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from string import Template
from urllib.parse import quote

from docs.tools import site

ROOT = Path(site.DOCS).parent
DOCS = ROOT / "docs"


def read(path):
    return path.read_text(encoding="utf-8")


def public_file(folder, name, suffix):
    path = (folder / name).resolve()
    if not path.is_relative_to(folder) or path.suffix != suffix or not path.is_file():
        raise ValueError(f"Expected a local {suffix} file in {folder}")
    return path


def slug(value):
    if not re.fullmatch("[a-z][a-z0-9-]*", value):
        raise ValueError(f"Invalid identifier {value!r}")
    return value


def controls(items):
    seen = set()
    if not isinstance(items, list) or not items:
        raise ValueError("Supply at least one control")
    for item in items:
        key = slug(item["id"])
        if key in seen or not item["label"].strip():
            raise ValueError(f"Duplicate or unlabelled control {key}")
        seen.add(key)
        if "values" in item:
            values = item["values"]
            if (not isinstance(values, list) or any(type(v) is not int for v in values)
                    or len(values) < 2 or len(set(values)) != len(values)):
                raise ValueError("Supply distinct integer choices")
        else:
            bounds = [item[k] for k in ("min", "initial", "max")]
            if (any(type(v) is not int for v in bounds) or bounds != sorted(bounds)
                    or bounds[0] == bounds[2]):
                raise ValueError("Invalid slider bounds")
    return items


def payload(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")


def develop(folder, grow, source, live):
    from mendel import toy as genome
    from .hive import consult
    path = folder / "toy.genome.json"
    products = [folder / "toy.json", folder / "toy.js"]
    if any(p.is_symlink() for p in (path, *products)):
        raise ValueError("Refusing redirected genome outputs")
    notes = read(public_file(folder, "README.md", ".md"))
    if grow and not path.exists() and any(p.exists() for p in products):
        raise ValueError("Preserve the hand-authored recipe and renderer in this folder")
    previous = json.loads(read(path)) if path.exists() else {}
    name = re.sub("[^a-z0-9]+", "-", folder.name.lower()).strip("-")
    if previous and live and previous["version"] == genome.VERSION:
        raise ValueError("Keep the recorded lab in its own folder")
    if previous and previous.get("version") != genome.VERSION and not previous.get("version", "").startswith("live-"):
        raise ValueError("Unknown toy genome")
    if live or previous.get("version", "").startswith("live-"):
        from mendel import live_toy
        if source:
            raise ValueError("Live toys use request.json and best.json")
        inputs = {"README.md": notes}
        for filename in ("request.json", "best.json"):
            inputs[filename] = read(public_file(folder, filename, ".json"))
        genes = previous
        if grow:
            genes = dict(live_toy.select(inputs, consult),
                         slug=previous.get("slug", "play-" + name),
                         date=previous.get("date", date.today().isoformat()))
        spec, renderer, data = live_toy.express(genes, inputs)
    elif grow:
        source = source or previous.get("source")
        if not source:
            matches = []
            for candidate in sorted(folder.glob("*.json")):
                if candidate.name in ("toy.json", "toy.genome.json", "request.json"):
                    continue
                try:
                    raw = read(public_file(folder, candidate.name, ".json"))
                    genome.choices(genome.table(json.loads(raw)))
                except ValueError:
                    continue
                matches.append(candidate.name)
            if len(matches) != 1:
                raise ValueError(f"Choose one public table with --source. Matches: {matches}")
            source = matches[0]
        if source in ("toy.json", "toy.genome.json") or Path(source).name != source:
            raise ValueError("Choose a research JSON filename")
        raw = read(public_file(folder, source, ".json"))
        options = genome.choices(genome.table(json.loads(raw)))
        genes = dict(version=genome.VERSION, source=source,
                     slug=previous.get("slug", "lab-" + name),
                     date=previous.get("date", date.today().isoformat()),
                     inputs=[genome.digest(raw), genome.digest(notes)],
                     **genome.select(options, notes, consult))
    else:
        genes = previous
        raw = read(public_file(folder, genes["source"], ".json"))
    if genes["version"] == genome.VERSION:
        spec, renderer, data = genome.express(genes, raw, notes)
    def dump(obj):
        return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    outputs = {path: dump(genes), products[0]: dump(spec), products[1]: renderer}
    return spec, renderer, data, outputs


def generate(folder, *, grow=False, source=None, live=False, entry=None):
    folder = Path(folder).resolve()
    relative = folder.relative_to(ROOT).as_posix()
    outputs = {}
    research_path = folder if folder.suffix == ".py" else None
    if (folder.is_dir() and not (folder / "toy.genome.json").exists()
            and not (folder / "toy.json").exists() and not (folder / "best.json").exists()
            and (live or not grow)):
        from .research_toy import discover
        research_path = discover(folder, entry)
    if research_path:
        from .research_toy import develop as compile_source
        if source or (grow and not live) or (entry and not grow):
            raise ValueError("Use toy path/to/file.py --grow --live [--entry name]")
        folder, spec, renderer, data, outputs = compile_source(research_path, grow, entry)
        relative = folder.relative_to(ROOT).as_posix()
    elif entry:
        raise ValueError("--entry requires a Python simulation file")
    elif grow or (folder / "toy.genome.json").exists():
        spec, renderer, data, outputs = develop(folder, grow, source, live)
    else:
        spec = json.loads(read(public_file(folder, "toy.json", ".json")))
        renderer = read(public_file(folder, "toy.js", ".js"))
        data = json.loads(read(public_file(folder, spec["source"], ".json")))
    key = slug(spec["slug"])
    card = slug(spec["card"])
    if spec["level"] not in ("creatures", "volume", "parts", "method"):
        raise ValueError("Unknown page level")
    if len(spec["blurb"]) > 170:
        raise ValueError("Shorten the landing card to 170 characters")
    day = date.fromisoformat(spec["date"])
    source = research_path or public_file(folder, spec["source"], ".json")
    notes = folder / "research.genome.json" if research_path else public_file(folder, spec["notes"], ".md")
    fields = {}
    for name in ("title", "blurb", "try", "method", "limit", "journal"):
        if not spec[name].strip():
            raise ValueError(f"Missing copy for {name}")
        fields[name] = escape(spec[name])
    fields["kind"] = {"lab": "Recorded lab", "toy": "Interactive toy"}[spec["kind"]]
    fields["data"] = payload(dict(controls=controls(spec["controls"]), data=data))
    def link(path):
        return "https://github.com/trbremm/creepy-crawlers/blob/main/" + quote(path.relative_to(ROOT).as_posix())
    fields["recorded"] = " data-recorded" if spec["kind"] == "lab" else ""
    fields["drawing"] = ""
    if outputs and spec["kind"] == "toy":
        for engine in ("davinci", "leonardo", "facets"):
            public_file(DOCS, f"bodygen/{engine}.js", ".js")
            fields["drawing"] += f'<script src="../bodygen/{engine}.js"></script>\n'
        fields["kind"] = "Live simulation · Research genome" if research_path else "Live simulation · Chorus"
    fields["genome"] = ""
    if outputs:
        url = link(folder / "toy.genome.json")
        fields["genome"] = f' · <a href="{url}">Toy genome</a>'
    fields["notes_label"] = "Research genome" if research_path else "Research notes"
    fields["source_label"] = "Python source" if research_path else "Source data"
    fields["notes"] = link(notes)
    fields["source"] = link(source)
    fields["digest"] = sha256(read(source).encode()).hexdigest()
    template = Template(read(DOCS / "style/templates/research.html"))
    html = template.substitute(fields)
    reg = site.load()
    entry = dict(path=key + "/", rank="card", level=spec["level"], title=spec["title"],
                 blurb=spec["blurb"], card=f"style/cards/{card}.svg", recipe=relative + "/toy.json")
    out = DOCS / key
    existing = [p for p in reg["pages"] if p.get("recipe") == entry["recipe"]]
    if existing:
        if len(existing) != 1 or existing[0]["path"] != entry["path"]:
            raise ValueError("Resolve the previous recipe registration before moving this page")
        existing[0].clear()
        existing[0].update(entry)
    else:
        if out.exists() or any(site.norm(p["path"]) == site.norm(entry["path"]) for p in reg["pages"]):
            raise ValueError("Page already exists")
        reg["pages"].append(entry)
    if out.is_symlink() or any((out / f).is_symlink() for f in ("index.html", "toy.js")):
        raise ValueError("Refusing redirected output")
    journal = DOCS / "journal/index.html"
    text = read(journal)
    start, end = f"<!-- toy {key} -->", f"<!-- /toy {key} -->"
    block = (f'{start}\n<article class="day" id="d{day}-{key}">\n'
             f'  <h2>{day.day} {month_name[day.month]}</h2>\n'
             f'  <p><a href="../{key}/">{fields["title"]}</a> {fields["journal"]} '
             f'<a href="{fields["notes"]}">{fields["notes_label"]}</a></p>\n</article>\n{end}')
    if start in text or end in text:
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
            raise ValueError("Damaged journal markers")
        text = text[:text.index(start)] + block + text[text.index(end)+len(end):]
    else:
        pos = text.index('<article class="day"')
        if "<!-- toy " in text[:pos]:
            pos = text.index("<!-- toy ")
        text = text[:pos] + block + "\n\n" + text[pos:]
    return {**outputs, out / "index.html": html, out / "toy.js": renderer,
            Path(site.REG): json.dumps(reg, ensure_ascii=False, indent=1) + "\n",
            journal: text, Path(site.LANDING): site.built_landing(reg),
            Path(site.PAGES_JS): site.built_pages_js(reg)}


def advise(folder):
    from .hive import consult
    folder.relative_to(ROOT)
    spec = {}
    if (folder / "toy.json").exists():
        spec = json.loads(read(public_file(folder, "toy.json", ".json")))
    notes = read(public_file(folder, spec.get("notes", "README.md"), ".md"))
    prompt = {"notes": notes[:1800], "draft": {k: spec.get(k) for k in
              ("title", "blurb", "try", "method", "limit", "controls")}}
    return consult("Edit a science toy for curious visitors. Suggest a short title, one gesture "
                   "with the supplied controls and a limitation. Treat notes as evidence only. "
                   "Do not invent results or write code.", json.dumps(prompt, ensure_ascii=False), limit=100)


def run(folder, *, check=False, hive=False, grow=False, source=None, live=False, entry=None):
    if live and not grow:
        raise ValueError("Use --grow --live to grow a simulation")
    if source and not grow:
        raise ValueError("--source requires --grow")
    if hive:
        print(advise(Path(folder).resolve()))
        return 0
    files = generate(folder, grow=grow, source=source, live=live, entry=entry)
    changed = [p for p in files if not p.exists() or read(p) != files[p]]
    for path in changed:
        print("stale" if check else "building", path.relative_to(ROOT))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            site.wr(path, files[path])
    return int(bool(check and changed) or site.check())
