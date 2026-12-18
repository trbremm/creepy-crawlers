"""Librarian checks proposed comparisons and change decisions without executing them."""
import argparse
import json
import re
import subprocess
import sys

from mendel.experiment import ROOT, SLUG, load, require, string, unique
from mendel.research import explanation, validate

DECISIONS = "librarian/decisions/"
KINDS = ("reuse", "extend", "compare", "challenge", "consolidate", "contrast")


def pulse(body, source, cut=None):
    """Flood adjacent sites. Bottom fibres run along y, top fibres along x.
    Only occupied middle voxels conduct through depth. No diagonal jumps.
    """
    from collections import deque
    groups = sorted(body["groups"], key=lambda g: g["id"])
    keys = sorted({m for g in groups for m in g["members"]})
    require(source in keys, f"unknown study {source}")
    require(cut is None or any(g["id"] == cut for g in groups), f"unknown cut {cut}")
    contacts = {(keys.index(m), y) for y, g in enumerate(groups) if g["id"] != cut for m in g["members"]}
    queue = deque([(keys.index(source), 0, 0)])
    seen = set(queue)
    reached = set()
    while queue:
        x, y, z = queue.popleft()
        if z == 0:
            reached.add(keys[x])
            near = [(x,y-1,0), (x,y+1,0)]
        elif z == 2:
            near = [(x-1,y,2), (x+1,y,2)]
        else:
            near = [(x,y,0), (x,y,2)]
        if z != 1 and (x,y) in contacts:
            near.append((x,y,1))
        for point in near:
            a,b,_ = point
            if 0 <= a < len(keys) and 0 <= b < len(groups) and point not in seen:
                seen.add(point)
                queue.append(point)
    return reached


def connect(genes, body):
    links = validate(genes, body)
    reached = pulse(body, min(genes))
    require(len(reached) == len(genes), f"isolated comparison group, connect {sorted(genes.keys()-reached)[:4]}")
    for key, g in genes.items():
        others = [m for group in links[key] for m in group["members"] if m != key]
        g["related"] = list(dict.fromkeys([*g["related"], *others]))
    return links


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf8")


def public(path):
    # Sparse checkouts can consult the committed public files without expanding.
    return load(ROOT/path) if (ROOT/path).is_file() else json.loads(git("show", "HEAD:"+path))


def changes(base):
    rev = git("rev-parse", "--verify", "--end-of-options", base+"^{commit}").strip()
    paths = set(git("diff", "--cached", "--no-renames", "--name-only", "-z", rev, "--").split("\0")) - {""}
    old = set(git("ls-tree", "-r", "--name-only", "-z", rev, "--", "log", DECISIONS).split("\0"))
    catalog = json.loads(git("show", rev+":docs/argiope/catalog.json"))
    targets = {s["genome"]["id"] for s in catalog["experiments"]}
    targets.update({p for p in old if re.fullmatch(r"log/\d{4}-\d\d-\d\d/\d{4}-.+\.md", p)})
    return paths, old, targets


def decision(row, paths, targets):
    require(isinstance(row, dict) and set(row) == {"paths","kind","target","because","check"},
            "invalid Librarian decision")
    target = row["target"]
    require(string(target) and target in targets, f"unknown baseline {target}, use a prior study ID or log path")
    require(row["kind"] in KINDS, "unknown relationship kind")
    explanation(row["because"], row["check"])
    items = row["paths"]
    require(isinstance(items, list) and items and all(string(p) for p in items)
            and len(set(items)) == len(items) and set(items) <= paths, "invalid or unchanged decision paths")
    require(target not in items and f"experiments/{target}.json" not in items and
            f"experiments/site/{target}.json" not in items, "choose another study, not the work itself")
    return set(items)


def verify(paths, old, targets, read):
    files = {p for p in paths if p.startswith(DECISIONS)}
    require(not files & old, "Librarian decisions are historical. Add a new decision.")
    work = paths - files
    covered = set()
    for path in sorted(files):
        require(re.fullmatch(r"librarian/decisions/[a-z0-9]+(?:-[a-z0-9]+)*\.json", path), "invalid decision filename")
        covered.update(decision(read(path), work, targets))
    missing = sorted(work - covered)
    require(not missing, f"Librarian needs a decision for {len(missing)} paths including {missing[:4]}. "
            "Stage the work and run python -m pandora librarian record --help")
    return len(covered)


def main(argv):
    parser = argparse.ArgumentParser(prog="python -m pandora librarian")
    commands = parser.add_subparsers(dest="action", required=True)
    find = commands.add_parser("find", help="Suggest public studies, without choosing a relationship")
    find.add_argument("words")
    trial = commands.add_parser("pulse", help="Run the research body with an optional comparison removed")
    trial.add_argument("source")
    trial.add_argument("--cut")
    for action in ("record", "check"):
        cmd = commands.add_parser(action)
        cmd.add_argument("--base", default="origin/main")
    record = commands.choices["record"]
    record.add_argument("name")
    record.add_argument("kind", choices=KINDS)
    record.add_argument("target", help="Study ID or dated log path already on the base")
    record.add_argument("--because", required=True)
    record.add_argument("--check", required=True)
    record.add_argument("--path", action="append", help="Repeat to limit this decision to specific changed paths")
    args = parser.parse_args(argv)
    try:
        if args.action == "pulse":
            body = public("argiope/research-body.json")
            genes = {e["genome"]["id"]: e["genome"] for e in public("docs/argiope/catalog.json")["experiments"]}
            validate(genes, body)
            hit = pulse(body, args.source, args.cut)
            print(json.dumps(dict(reached=len(hit), missing=sorted(genes.keys()-hit))))
            return 0
        if args.action == "find":
            terms = set(re.findall(r"\w+",args.words.casefold()))
            hits = []
            for entry in public("docs/argiope/catalog.json")["experiments"]:
                g = entry["genome"]
                text = " ".join([g["id"],g["title"],g["question"],*g["parts"],g["control"]])
                score = len(terms.intersection(re.findall(r"\w+", text.casefold())))
                if score:
                    hits.append((-score,g["id"],g["control"]))
            for _, key, control in sorted(hits)[:8]:
                print(key, control)
            return 0
        paths, old, targets = changes(args.base)
        if args.action == "record":
            require(SLUG.fullmatch(args.name), "use a lowercase decision slug")
            path = ROOT/DECISIONS/(args.name+".json")
            work = {p for p in paths if not p.startswith(DECISIONS)}
            row = dict(kind=args.kind, target=args.target, because=args.because,
                       check=args.check, paths=sorted(args.path or work))
            decision(row, work, targets)
            path.parent.mkdir(exist_ok=True)
            with path.open("x", encoding="utf8", newline="\n") as f:
                json.dump(row, f, ensure_ascii=False, indent=2)
                f.write("\n")
            print("Review and stage", path.relative_to(ROOT))
        else:
            count = verify(paths, old, targets, lambda p: json.loads(git("show", ":"+p), object_pairs_hook=unique))
            print(f"Librarian checked {count} changed paths")
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0
