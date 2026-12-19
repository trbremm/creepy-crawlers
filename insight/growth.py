"""Build the derived shelf only from approved operations and independent probes."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import subprocess
import sys

from pandora.recipe_hive import compose, investigate
from . import ROOT, Shelf, catalog, load, scan
from . import events, selective, suppliers as s

GROWN = ROOT/"insight/grown.json"
BASE = ROOT/"insight/shelf.json"

# A vocabulary and a test contract per domain. No study IDs or recipe edges.
DOMAINS = {
    **selective.DOMAINS,
    "paired-events": events.CONTRACT,
    "gaps": ({s.PARITY}, {
        "Square grid": "grid", "Ring of cells": "ring", "Delayed link": "circuit",
        "Spark": "hits", "Flash detector": "gaps"}),
    "player": ({s.FREEZE, s.EVIDENCE}, {
        "Nine sensors": "bits", "Learned weights": "labels", "Colony": "colony",
        "Delayed links": "history", "Linear reader": "player", "Reader": "player"}),
}

FILES = {"insight/__init__.py", "insight/suppliers.py", "insight/growth.py", "insight/investigate.cjs",
         "pandora/recipe_hive.py", "docs/recursive-hive/core.js", "insight/shelf.json"}
DATA = {"paired-events": events.FILES, "player": {"insight/player.cjs", "volumes/genome_colonies.cjs",
                   "volumes/genome_foragers.cjs", "volumes/hive_ca/brains.json",
                   "volumes/results/genome_colonies.json", "erasure/examples.json", s.EVIDENCE},
        "gaps": {"volumes/artifacts.py"}}


DATA.update({goal: selective.FILES for goal in selective.DOMAINS})


def fingerprint(root, names):
    result = {}
    for name in sorted(names):
        path = (root/name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Missing local dependency {name}")
        result[name] = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return result


def digest(record):
    return sha256(json.dumps(record, sort_keys=True, allow_nan=False).encode()).hexdigest()


def combine(root, base, record):
    """Cold scan checks provenance without running experiments or subprocesses."""
    if not isinstance(record, dict) or set(record) != {"recipes","studies","proofs","files","digest"}:
        raise ValueError("Invalid generated shelf")
    body = {k:v for k,v in record.items() if k != "digest"}
    if (digest(body) != record["digest"] or fingerprint(root, record["files"]) != record["files"]):
        raise ValueError("Stale generated shelf. Run --verify or --base before --grow")
    book = dict(base)
    for section in ("recipes", "studies"):
        if base[section].keys() & record[section].keys():
            raise ValueError("Generated recipe would shadow an existing entry")
        book[section] = {**base[section], **record[section]}
    return book


def compile_plan(plan, base):
    """Reuse identical contracts, including the original hand-declared fitter."""
    names, additions = {}, {}
    for port, op in plan.items():
        spec = dict(operation=op.source, provides=port,
                    requires={names[key]: key for key in op.inputs})
        existing = [name for name, old in base.items() if old == spec
                    and (not name.startswith("grown-") or name == "grown-"+op.name)]
        if len(existing) > 1:
            raise ValueError(f"Ambiguous prior recipe for {port}")
        if existing:
            names[port], = existing
        else:
            name = "grown-" + op.name
            if name in base or name in additions:
                raise ValueError(f"Conflicting recipe identity {name}")
            additions[name] = spec
            names[port] = name
    return names, additions


def select(goal, suppliers, base, entries):
    plans, predictions = {}, {}
    if goal == "gaps":
        truth = {"8-0": 8, "8-1": 9}
        probe = s.clock
    elif goal in selective.DOMAINS:
        truth, probe = selective.TRUTH, selective.probe
    elif goal == "paired-events":
        truth = events.totals(load(ROOT/events.EVIDENCE)[:2])
        probe = events.probe
    elif goal == "heading":
        from .transfer import measure, reference
        truth, probe = reference(), measure
    else:
        errors = load(ROOT/s.EVIDENCE)["models"]["11"]["errors"]
        truth = dict(intact=errors["bitsOut"], cut=errors["cut"])
        probe = s.player
    for plan in compose(goal, suppliers):
        key = "/".join(op.name for op in plan.values())
        if key in plans or len(plans) >= 128:
            raise ValueError("Duplicate or excessive alternatives")
        # No trial before the entire candidate passes the registry and join checks.
        names, extra = compile_plan(plan, base["recipes"])
        shelf = Shelf(entries, dict(base, recipes={**base["recipes"], **extra}))
        route = shelf.plan([goal], {goal:[names[goal], goal]})
        if route["status"] != "mapped":
            raise ValueError(f"Missing registered supplier for {key}: {route['gaps']}")
        plans[key] = plan
        predictions[key] = probe(plan)
    verdict = investigate(predictions, truth)
    if verdict["status"] != "resolved":
        raise ValueError(f"{goal} discovery {verdict['status']}: {predictions}")
    winner, = verdict["candidates"]
    return plans[winner], dict(predictions=predictions, truth=truth, hive=verdict)


def replay(shelf, goal, name, suppliers):
    """Reconstruct only approved joins from the serialized plan. No dynamic imports."""
    route = shelf.plan([goal], {goal:[name, goal]})
    if route["status"] != "mapped":
        raise ValueError("Blocked replay")
    plan = {}
    for step in route["order"]:
        port = step["provides"]
        inputs = list(step["requires"].values())
        matches = [op for op in suppliers if op.output == port and op.source == step["source"]
                   and sorted(op.inputs) == sorted(inputs)]
        if step["recipe"].startswith("grown-"):
            # Siblings may share the same source file, port and input types.
            matches = [op for op in matches if step["recipe"] == "grown-"+op.name]
        if len(matches) != 1 or port in plan:
            raise ValueError(f"Unknown or ambiguous replay operation {port}")
        plan[port], = matches
    return plan


def grow():
    base = load(BASE)
    entries = catalog(ROOT)
    report = scan(base_only=True)
    studies, recipes, proofs = {}, {}, {}
    files = set(FILES)
    s.develop.cache_clear()
    for goal, (anchors, ports) in DOMAINS.items():
        targets = {}
        for row in report["studies"]:
            if row["description"] or row["id"] in base["studies"]:
                continue
            study = load(ROOT/row["path"])
            parts = study["parts"]
            if not anchors.issubset(study["sources"]) or not set(parts).issubset(ports):
                continue
            if goal not in {ports[part] for part in parts}:
                continue
            if row["id"] in studies:
                raise ValueError("Competing domain contracts")
            targets[row["id"]] = parts
            files.add(row["path"])
        if not targets:
            continue
        ops = selective.OPS.get(goal, events.OPS if goal == "paired-events" else s.OPS)
        plan, proof = select(goal, ops, base, entries)
        names, additions = compile_plan(plan, {**base["recipes"], **recipes})
        recipes.update(additions)
        saved = json.loads(json.dumps(dict(base, recipes={**base["recipes"], **recipes}), sort_keys=True))
        restored = replay(Shelf(entries, saved), goal, names[goal], ops)
        if restored != plan:
            raise ValueError("Round trip changed a supplier")
        if goal in selective.DOMAINS:
            control = selective.probe(restored, fresh=True)
        elif goal == "paired-events":
            control = events.probe(restored, fresh=True)
        else:
            control = s.verify_clock(restored) if goal == "gaps" else s.player(restored, fresh=True)
        proofs[goal] = dict(proof, studies=sorted(targets), control=control)
        files.update(DATA[goal])
        files.update(op.source for candidate in compose(goal, ops) for op in candidate.values())
        for key, parts in targets.items():
            bindings = {part: [names[ports[part]], ports[part]] for part in parts}
            studies[key] = dict(parts=bindings)
    # Keep the original clock binding as a control and add the transferred route.
    from . import transfer
    ports = {"Spring cloud":"cloud", "Directed readout":"axes",
             "Arrow network":"heading", "Fading trace":"trace"}
    targets = []
    for row in report["studies"]:
        if row["description"] or row["id"] in base["studies"] or row["id"] in studies:
            continue
        study = load(ROOT/row["path"])
        if set(study["parts"]) == set(ports) and transfer.HEADING in study["sources"]:
            targets.append(row)
    if targets and "gaps" in proofs:
        result = transfer.rebuild(base, entries)
        for key, spec in result["recipes"].items():
            if recipes.setdefault(key, spec) != spec:
                raise ValueError(f"Transfer changed prior recipe {key}")
        files.update(transfer.FILES)
        for path, source, _ in transfer.questions.inventory():
            files.update((path, source))
        names = result["roots"]["heading"]
        for row in targets:
            files.add(row["path"])
            studies[row["id"]] = dict(parts={k:[names[v],v] for k,v in ports.items()})
        proofs["heading"] = dict(result["trials"]["heading"], discovery=result["discovery"],
                                 studies=sorted(row["id"] for row in targets))
        proofs["gaps"]["alternative"] = dict(result["trials"]["gaps"],
                                             recipe=result["roots"]["gaps"]["gaps"])
    if not studies:
        raise ValueError("No supported gaps found")
    record = dict(recipes=recipes, studies=studies, proofs=proofs, files=fingerprint(ROOT, files))
    record["digest"] = digest(record)
    shelf = Shelf(entries, combine(ROOT, base, record))
    for study in studies.values():
        if shelf.plan(list(study["parts"]), study["parts"])["status"] != "mapped":
            raise ValueError("Incomplete final plan")
    return record


def publish(record, path=GROWN):
    if path.exists():
        previous = load(path)
        if previous == record:
            return
        if not isinstance(previous, dict) or any(
                not isinstance(previous.get(k), dict) or not previous[k].keys() <= record[k].keys()
                for k in ("recipes", "studies", "proofs")):
            raise ValueError("Refusing to drop a previous recipe, study or proof")
        for section in ("recipes", "studies"):
            if any(record[section][k] != v for k,v in previous[section].items()):
                raise ValueError("Conflicting prior binding. Review the shelf before replacing it")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf8",
                                     newline="\n") as temp:
        tmp = Path(temp.name)
        json.dump(record, temp, indent=2, sort_keys=True, allow_nan=False)
        temp.write("\n")
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def run(verify):
    record = grow()
    if verify:
        if not GROWN.is_file() or load(GROWN) != record:
            raise ValueError("Offline replay differs from the generated shelf")
    else:
        # No writes from the replay worker. Its only output is a content digest.
        cold = subprocess.check_output([sys.executable, "-B", "-c",
            "from insight.growth import grow; print(grow()['digest'])"],
            cwd=ROOT, timeout=180, text=True)
        if cold.strip() != record["digest"]:
            raise ValueError("Fresh process changed the result")
        publish(record)
    return dict(action="verified" if verify else "grown", studies=sorted(record["studies"]),
                recipes=len(record["recipes"]), proofs=record["proofs"], digest=record["digest"])
