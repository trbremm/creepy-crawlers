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


def generate(folder):
    folder = Path(folder).resolve()
    relative = folder.relative_to(ROOT).as_posix()
    recipe = public_file(folder, "toy.json", ".json")
    spec = json.loads(read(recipe))
    key = slug(spec["slug"])
    card = slug(spec["card"])
    if spec["level"] not in ("creatures", "volume", "parts", "method"):
        raise ValueError("Unknown page level")
    if len(spec["blurb"]) > 170:
        raise ValueError("Shorten the landing card to 170 characters")
    day = date.fromisoformat(spec["date"])
    source = public_file(folder, spec["source"], ".json")
    notes = public_file(folder, spec["notes"], ".md")
    renderer = public_file(folder, "toy.js", ".js")
    data = json.loads(read(source))
    fields = {}
    for name in ("title", "blurb", "try", "method", "limit", "journal"):
        if not spec[name].strip():
            raise ValueError(f"Missing copy for {name}")
        fields[name] = escape(spec[name])
    fields["kind"] = {"lab": "Recorded lab", "toy": "Interactive toy"}[spec["kind"]]
    fields["data"] = payload(dict(controls=controls(spec["controls"]), data=data))
    def link(path):
        return "https://github.com/trbremm/creepy-crawlers/blob/main/" + quote(path.relative_to(ROOT).as_posix())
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
             f'<a href="{fields["notes"]}">Research notes</a></p>\n</article>\n{end}')
    if start in text or end in text:
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
            raise ValueError("Damaged journal markers")
        text = text[:text.index(start)] + block + text[text.index(end)+len(end):]
    else:
        pos = text.index('<article class="day"')
        if "<!-- toy " in text[:pos]:
            pos = text.index("<!-- toy ")
        text = text[:pos] + block + "\n\n" + text[pos:]
    return {out / "index.html": html, out / "toy.js": read(renderer),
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


def run(folder, *, check=False, hive=False):
    if hive:
        print(advise(Path(folder).resolve()))
        return 0
    files = generate(folder)
    changed = [p for p in files if not p.exists() or read(p) != files[p]]
    for path in changed:
        print("stale" if check else "building", path.relative_to(ROOT))
        if not check:
            path.parent.mkdir(exist_ok=True)
            site.wr(path, files[path])
    return int(bool(check and changed) or site.check())
