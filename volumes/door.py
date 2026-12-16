"""The shelf door: which parts meet the conditions for joining a compiled board.

Warning only (stage 1 of volumes/PLAN_ir.md). Nothing here changes an artifact or fails a build;
`--strict` exists so the owner can later turn the door into a gate with one flag.

    python -m volumes.door                  # counts, ready parts only
    python -m volumes.door --all            # every part
    python -m volumes.door --part relay_avg_s3
    python -m volumes.door --json
    python -m volumes.door --boards [--strict] [--match 'strip_*.json']   # parts each board selects

Conditions, each read from the part's metadata without loading weights:
  port      the school recorded the part's port (what it reads and writes)
  links     density-averaged links recorded (owner rule 12-08); summed or silent fails
  density   results at other densities recorded: a `density` block (schema below) or the
            older bar_density + density_test pair
  made_of   the part says what it is made of (volume, tensor, ...), PR 170
  no_hand   no input declared as a handwritten scaffold
  compiles  the compiler can load these weights into a board (an exported kernel exists)

`density` block in a part's JSON (written by library/density_status.py --write; null = not tested):
    "density": {"verdict": ..., "tested": {"0.5": false, "1": true, "2": true, "3": true},
                "bar": "the criterion each density was held to", "seeds": 3,
                "source": "log/... or results/... file with the numbers"}
"""
import argparse
from collections import Counter
import json
import sys
from pathlib import Path

from . import shelves as S

CONDITIONS = ("port", "links", "density", "made_of", "no_hand", "compiles")


def exported_ids(root=S.ROOT):
    """Shelf ids whose weights the compiler can load: volumes/boards/*.weights.json and the generic
    strip kernel's exports volumes/boards/strip/<id>.d<density>.weights.json."""
    ids = set()
    boards = root/"volumes/boards"
    paths = [*boards.glob("*.weights.json"), *(boards/"strip").glob("*.weights.json")]
    for path in sorted(paths, key=lambda p: p.as_posix()):
        data = json.loads(path.read_bytes())
        if isinstance(data, dict) and data.get("id"):
            ids.add(data["id"])
    return ids


def density_record(meta):
    """(state, passed densities or None). state: 'recorded', 'legacy' or 'none'."""
    block = meta.get("density")
    tested = block.get("tested") if isinstance(block, dict) else None
    # A record counts only if some density other than 1x was actually tested (true or false);
    # None marks an untested density (a written-down gap), which the door still counts as missing.
    if isinstance(tested, dict) and any(float(k) != 1 and isinstance(v, bool) for k, v in tested.items()):
        passed = sorted(float(k) for k, ok in block["tested"].items() if ok is True)
        return "recorded", passed
    if meta.get("bar_density") and meta.get("density_test"):
        return "legacy", None
    return "none", None


def check(meta, row, compilable):
    d, _ = density_record(meta)
    return dict(port=bool(row["port"]), links=S.links(meta) == "averaged", density=d != "none",
                made_of=S.made_of(meta) != "undeclared",
                no_hand=not any("(hand" in str(v) for v in (meta.get("scaffolds") or {}).values()),
                compiles=row["id"] in compilable)


def report(folder=S.PARTS, everything=False):
    data = S.inventory(folder)
    compilable = exported_ids()
    rows = []
    for r in data["parts"]:
        if not everything and r["status"] != "ready":
            continue
        meta = json.loads((folder/(r["id"]+".json")).read_bytes())
        c = check(meta, r, compilable)
        rows.append(dict(id=r["id"], status=r["status"], job=r["job"], checks=c,
                         missing=[k for k in CONDITIONS if not c[k]]))
    return rows


def board_warnings(spec, folder=S.PARTS):
    """Warnings for the parts a board descriptor selects. Printed by build; never blocks it."""
    parts = spec.get("parts") or ({"part": spec["part"]} if "part" in spec else {})
    out = []
    for key, part in parts.items():
        pid = part.get("id")
        label = "part" if key == "part" else f"part {key}"
        if not pid:
            out.append(f"{label} ({part.get('kernel')}): not on the shelf index; its density range, links and "
                       "readiness are unchecked")
            continue
        assembly = S.ROOT/"volumes"/"assemblies"/(pid+".json")
        if part.get("kernel") == "strip" and assembly.is_file():   # a chain of shelf pieces: each piece passes the door
            spec_a = json.loads(assembly.read_bytes())
            pieces = sorted({p.removesuffix("@1x") for p, _ in spec_a.get("pieces", [[spec_a.get("part"), 1]])})
            out += [f"{label} ({pid}) {w}" for w in board_warnings(
                {"parts": {p: dict(kernel="strip", id=p, density=part.get("density")) for p in pieces}}, folder)]
            continue
        path = folder/(pid+".json")
        if not path.is_file():
            out.append(f"{label}: {pid} has no shelf metadata")
            continue
        meta = json.loads(path.read_bytes())
        if meta.get("ready") is not True or meta.get("held"):
            out.append(f"{label}: {pid} is not marked ready on the shelf")
        if S.links(meta) != "averaged":
            out.append(f"{label}: {pid} does not record density-averaged links")
        state, passed = density_record(meta)
        want = part.get("density")
        if state == "none":
            out.append(f"{label}: {pid} records no density results; density {want} is unchecked")
        elif state == "recorded" and want is not None and float(want) not in passed:
            out.append(f"{label}: {pid} was not shown to work at density {want} (passed {passed})")
    return out


def board_report(folder=S.ROOT/"volumes/boards", match="*.json"):
    """{board file: warnings} for every wiring file in volumes/boards (owner decision D1, 12-12)."""
    out = {}
    for path in sorted(folder.glob(match), key=lambda p: p.name):
        if path.suffix != ".json" or path.name.endswith((".replay.json", ".weights.json")):
            continue
        spec = json.loads(path.read_bytes())
        if isinstance(spec, dict) and "modules" in spec:
            out[path.name] = board_warnings(spec)
    return out


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python -m volumes.door", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--all", action="store_true", help="Every part, not only those marked ready")
    cli.add_argument("--part", help="One part id")
    cli.add_argument("--json", action="store_true")
    cli.add_argument("--strict", action="store_true", help="Exit 1 if any listed part misses a condition")
    cli.add_argument("--boards", action="store_true", help="Check the parts each board selects")
    cli.add_argument("--match", default="*.json", help="With --boards: which board files (glob)")
    args = cli.parse_args(argv)
    if args.boards:
        report_ = board_report(match=args.match)
        for name, lines in report_.items():
            print(f"{'pass' if not lines else 'FAIL'}  {name}")
            for line in lines:
                print("        ", line)
        return 1 if args.strict and any(report_.values()) else 0
    rows = report(everything=args.all or bool(args.part))
    if args.part:
        rows = [r for r in rows if r["id"] == args.part]
        if not rows:
            cli.error(f"No part {args.part}")
    if args.json:
        print(json.dumps(rows, ensure_ascii=True))
    elif args.part:
        r, = rows
        print(f"{r['id']} ({r['status']}, {r['job']})")
        for k in CONDITIONS:
            print(f"  {'pass' if r['checks'][k] else 'MISS'}  {k}")
    else:
        n = len(rows)
        print(f"Shelf door ({'all' if args.all else 'ready'} parts: {n}). Warning only; see volumes/PLAN_ir.md")
        for k in CONDITIONS:
            ok = sum(r["checks"][k] for r in rows)
            print(f"  {k:9} {ok:4} of {n} pass")
        through = sum(not r["missing"] for r in rows)
        print(f"  through the door: {through} of {n}")
        first = Counter(r["missing"][0] for r in rows if r["missing"])
        print("  first missing condition:", ", ".join(f"{k} {v}" for k, v in first.most_common()))
    bad = [r for r in rows if r["missing"]]
    return 1 if args.strict and bad else 0


if __name__ == "__main__":
    sys.exit(main())
