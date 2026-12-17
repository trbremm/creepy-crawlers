"""Mendel's display genome. Only validated data and drawing choices cross into the page."""
from collections import defaultdict
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
from statistics import mean

MARKS = ("stems", "beads")
VERSION = "recorded-table-v1"


def digest(text):
    return sha256(text.encode("utf8")).hexdigest()


def flatten(record, prefix=""):
    for name, value in record.items():
        key = prefix + name
        if isinstance(value, dict):
            yield from flatten(value, key + ".")
        elif re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_. -]{0,35}", key):
            yield key, value


def table(data):
    """Expand a list of runs, optionally carrying labels into each run's rows."""
    if isinstance(data, dict):
        data = data.get("rows")
    if not isinstance(data, list) or not data:
        raise ValueError("Expected a JSON record array or rows table")
    rows = []
    for run in data:
        if not isinstance(run, dict):
            raise ValueError("Expected record objects")
        children = run.get("rows", [{}])
        if not isinstance(children, list) or not children:
            raise ValueError("Expected nonempty rows")
        for child in children:
            if not isinstance(child, dict) or set(child).intersection(run):
                raise ValueError("Expected rows without shadowed fields")
            pairs = list(flatten(run)) + list(flatten(child))
            row = dict(pairs)
            if len(row) != len(pairs):
                raise ValueError("Ambiguous column name")
            rows.append(row)
    if not 2 <= len(rows) <= 10000:
        raise ValueError("Need 2 to 10000 measurements")
    return rows


def choices(rows):
    numeric, labels = {}, []
    for key in rows[0]:
        values = [r.get(key) for r in rows]
        if all(type(v) in (float, int) and abs(v) < 1e100 and isfinite(v) for v in values):
            if key.lower() not in ("seed", "id", "run") and len(set(values)) > 1:
                numeric[key] = len(set(values))
        elif all(isinstance(v, str) and 0 < len(v) <= 24 for v in values) and 2 <= len(set(values)) <= 7:
            labels.append(key)
    if not numeric:
        raise ValueError("No varying numeric measurement shared by all records")
    # Prefer a repeated experimental setting. Never invent buckets for continuous values.
    axes = [k for k, n in numeric.items() if n <= 16 and len(numeric) > 1]
    axis = min(axes, key=numeric.get, default=None)
    if axis is None and len(rows) > 16:
        raise ValueError("Need a compact axis or a smaller public table")
    return dict(axis=axis, group=next(iter(labels), None),
                measures=[k for k in numeric if k != axis][:8])


def select(options, notes, ask):
    names = options["measures"]
    grammar = 'root ::= (' + ' | '.join(f'"{i}"' for i in range(len(names))) + ') " " ("stems" | "beads")'
    prompt = dict(notes=notes[:900], axis=options["axis"], group=options["group"],
                  measurements=dict(enumerate(names)))
    answer = ask("Design a recorded lab. Pick the most informative measurement from the notes, "
                 "then a drawing. Stems show distance from zero. Beads show individual readings. "
                 "Return just the measurement number, space and drawing.",
                 json.dumps(prompt, ensure_ascii=False), 12, grammar=grammar).strip()
    if answer not in {f"{i} {mark}" for i in range(len(names)) for mark in MARKS}:
        raise ValueError("Hive choice outside the toy grammar")
    index, mark = answer.split()
    return dict(**options, first=names[int(index)], mark=mark)


def label(name):
    return name.replace("_", " ").replace(".", " ")


def express(genes, source, notes):
    """Decode a saved genome without calling a model or executing research code."""
    required = {"version", "slug", "date", "inputs", "source", "axis", "group", "measures", "first", "mark"}
    if set(genes) != required:
        raise ValueError("Unexpected genome fields")
    if genes["version"] != VERSION or genes["mark"] not in MARKS:
        raise ValueError("Unknown display genome or mark")
    if genes["inputs"] != [digest(source), digest(notes)]:
        raise ValueError("Research changed. Review inputs and run --grow to refresh the genome")
    rows = table(json.loads(source))
    options = choices(rows)
    if any(genes[k] != v for k, v in options.items()) or genes["first"] not in options["measures"]:
        raise ValueError("Genome does not match the recorded fields")
    axis, group = genes["axis"], genes["group"]
    names = sorted(genes["measures"], key=lambda k: k != genes["first"])
    labels = list(dict.fromkeys(r[group] for r in rows)) if group else ["All rows"]
    xs = sorted({r[axis] for r in rows}) if axis else list(range(1, len(rows)+1))
    cells = defaultdict(list)
    for i, row in enumerate(rows):
        cells[row[group] if group else labels[0], row[axis] if axis else i+1].append(row)
    series = []
    for name in names:
        grid = []
        for group_name in labels:
            line = []
            for x in xs:
                values = [r[name] for r in cells[group_name, x]]
                line.append(dict(mean=mean(values), values=values) if values else None)
            grid.append(line)
        series.append(dict(name=label(name), grid=grid))
    xname = label(axis or "row")
    controls = [dict(id="column", label=xname.capitalize(), min=1, initial=1, max=len(xs), captions=xs)]
    for key, title, values in (("group", label(group or "group").capitalize(), [label(v) for v in labels]),
                               ("metric", "Measure", [s["name"] for s in series])):
        if len(values) > 1:
            controls.append(dict(id=key, label=title, values=list(range(len(values))), captions=values))
    title = next((line[2:].strip() for line in notes.splitlines() if line.startswith("# ")), "")
    if not 0 < len(title) <= 86:
        title = f"How does {label(names[0])} vary by {xname}?"
    gesture = f"Move the marker along the {xname} axis. Read the mean at each position."
    if group:
        gesture += " Switch groups to compare readings at the same position."
    drawing = ("Stems run from zero to the mean. Beads show individual readings "
               "with a ring around their mean.")
    recipe = dict(slug=genes["slug"], kind="lab", level="method", card="volume-chorus",
                  title=title, date=genes["date"], source=genes["source"], notes="README.md",
                  blurb=f"Follow the mean of “{label(names[0])}” as you change “{xname}”. Explore {len(rows)} recorded observations.",
                  journal=gesture, method=drawing + " The scale stays fixed across groups for each measure. "
                  "Positions are equally spaced. Gaps mean no recorded value.",
                  limit="Recorded observations only. Each matching row has equal weight. "
                  "Moving the marker does not run the experiment again.",
                  controls=controls)
    recipe["try"] = gesture
    if group:
        recipe["method"] += f" Each line represents one {label(group)}."
    recipe["method"] += " The plotted fields are " + ", ".join(names) + "."
    data = dict(xs=xs, axis=xname, labels=labels, series=series, genome=genes)
    template = Path(__file__).with_name("toy_renderer.js").read_text(encoding="utf8")
    renderer = template.replace('"__MARK__"', json.dumps(genes["mark"]))
    return recipe, renderer, data
