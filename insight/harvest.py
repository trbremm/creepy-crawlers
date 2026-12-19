"""Rebuild pinned suppliers and bind matching public records as data only."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import ROOT, Shelf, catalog, load
from . import growth
from librarian import health


def inputs(repo, revision):
    """Use only the public catalog and definition names at the requested commit."""
    files = health.git(repo, "ls-tree", "-r", "--name-only", revision, "--", "experiments")
    names = [name for name in files.decode().splitlines() if name.endswith(".json")]
    authored = [p for p in names if not p.startswith("experiments/site/")]
    raw = health.blobs(repo, revision, [*authored, "docs/argiope/catalog.json"])
    records = json.loads(raw["docs/argiope/catalog.json"])["experiments"]
    studies = {}
    published = {}
    for item in records:
        g = item["genome"]
        key = g["id"]
        if key in studies or g["phase"] != "ship":
            raise ValueError("Invalid or duplicate public study")
        published[key] = g
        studies[key] = dict(parts=g["parts"], hashes=item["sha256"], kind="adapted")
    for path in authored:
        gene = json.loads(raw[path])
        key = gene["id"]
        if key != Path(path).stem:
            raise ValueError("Experiment identity changed")
        if gene["phase"] == "draft" and key not in studies:
            studies[key] = dict(parts=gene["parts"], hashes={}, kind="draft")
            continue
        row = studies[key]
        # The Librarian extends related links when it builds the public catalog.
        if (row["kind"] != "adapted" or
                dict(gene, related=published[key]["related"]) != published[key]):
            raise ValueError("Stale public study")
        row.update(kind="authored")
    # Check evidence against Git itself. Receipts alone never establish provenance.
    pinned = load(growth.GROWN)["files"]
    cited = set(pinned).intersection(k for r in studies.values() for k in r["hashes"])
    actual = health.blobs(repo, revision, cited)
    valid = {k for k,v in actual.items()
             if hashlib.sha256(v.replace(b"\r\n", b"\n")).hexdigest() == pinned[k]}
    for row in studies.values():
        hashes = row.pop("hashes")
        row["sources"] = sorted(k for k in hashes if k in valid and hashes[k] == pinned[k])
    return dict(revision=revision, studies=studies)


def templates(record):
    from .transfer import HEADING
    for goal, proof in record["proofs"].items():
        anchors = {HEADING} if goal == "heading" else growth.DOMAINS[goal][0]
        ports = {}
        for key in proof["studies"]:
            for name, binding in record["studies"][key]["parts"].items():
                if ports.setdefault(name, binding) != binding:
                    raise ValueError("Conflicting skill templates")
        yield goal, anchors, ports


def bind(row, rules):
    if row["kind"] == "draft":
        return dict(status="draft")
    parts = set(row["parts"])
    matches = {}
    for goal, anchors, bindings in rules:
        if (parts <= bindings.keys() and anchors.issubset(row["sources"])
                and any(bindings[k][1] == goal for k in parts)):
            matches[goal] = {k: bindings[k] for k in sorted(parts)}
    if len(matches) != 1:
        return dict(status="ambiguous" if matches else "unmapped", parts=sorted(parts))
    goal, = matches
    return dict(status="verified", goal=goal, bindings=matches[goal])


def extract(snapshot):
    record = growth.grow()
    if record != load(growth.GROWN):
        raise ValueError("Pinned Insight shelf failed replay")
    base = load(growth.BASE)
    shelf = Shelf(catalog(ROOT), growth.combine(ROOT, base, record))
    rules = list(templates(record))
    rows = {}
    for key, row in snapshot["studies"].items():
        result = bind(row, rules)
        if result["status"] == "verified":
            plan = shelf.plan(row["parts"], result["bindings"])
            if plan["status"] != "mapped":
                raise ValueError("Unresolved supplier")
            result["steps"] = [s["recipe"] for s in plan["order"]]
        elif key in base["studies"] and result["status"]=="unmapped":
            result["status"] = "manual"
        rows[key] = dict(result, kind=row["kind"])
    counts = Counter(r["status"] for r in rows.values())
    summary = dict(scanned=len(rows), authored=sum(r["kind"]=="authored" for r in rows.values()),
                   adapted=sum(r["kind"]=="adapted" for r in rows.values()),
                   recipes=len(record["recipes"]), counts=dict(counts), shelf=record["digest"])
    missing = Counter(part for row in rows.values() if row["status"]=="unmapped"
                      and row["kind"]=="authored" for part in row["parts"])
    summary["recurring_gaps"] = {k:n for k,n in sorted(missing.items()) if n>1}
    result = dict(summary=summary, studies=rows, verified=record)
    if "practice" in snapshot:
        from .learning import consolidate
        consolidate(result, snapshot["practice"])
    return result


def promote(path, result, repeat, paused):
    if paused or result != repeat:
        raise ValueError("Insight stopped or cold replay disagreed")
    from .learning import retain
    old = load(path) if path.exists() else {}
    retain(old, result)
    if old:
        previous = old["verified"]
        for section in ("recipes","studies","proofs"):
            current = result["verified"][section]
            if any(k not in current or (section!="proofs" and current[k]!=v)
                   for k,v in previous[section].items()):
                raise ValueError("Prior verified skill would change")
    from librarian.homeostasis import write
    write(path, result)


def harvest(repo, home, runtime, revision, *, backfill=False):
    """Two fresh isolated processes. Only promote an exact replay outside Git."""
    dest = home/"insight"
    dest.mkdir(exist_ok=True)
    file = dest/("backfill.json" if backfill else "latest.json")
    from .learning import prepare
    snapshot = inputs(repo, revision)
    last = load(file)["summary"].get("learning", {}) if file.exists() else {}
    snapshot["practice"] = prepare(repo, snapshot, last.get("epoch", 0) + 1)
    paused = lambda: any((home/p).exists() for p in ("STOP","STOP-INSIGHT"))
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        source = Path(tmp)/"inputs.json"
        source.write_text(json.dumps(snapshot), encoding="utf8")
        def run():
            if paused():
                raise InterruptedError("Paused before extraction")
            proc = subprocess.run([sys.executable, "-I", "-B", "-S", str(ROOT/"librarian/wake.py"),
                                   "extract", str(source)], cwd=ROOT, timeout=360,
                                  capture_output=True, check=True)
            return json.loads(proc.stdout)
        first = run()
        second = run()
        for result in (first, second):
            result.update(snapshot=revision, runtime=runtime)
        promote(file, first, second, paused())
        return dict(first["summary"], snapshot=revision, runtime=runtime, replay=True)
