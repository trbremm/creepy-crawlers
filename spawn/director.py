"""Local SPAWN notebook. Only the agent chooses and performs experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "spawn/local/director"
COST = ("read", "probe", "study")
VALUE = ("blocks", "decides", "explores")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def string(obj, key):
    value = obj.get(key)
    require(isinstance(value, str) and value.strip(), f"missing {key}")
    return value


def slug(value):
    require(re.fullmatch(r"[a-z][a-z0-9-]{0,62}", value), "use a lowercase slug")
    return value


def fingerprint(name):
    path = (ROOT / name).resolve()
    require(path.is_relative_to(ROOT) and not Path(name).is_absolute(), "use lab-relative evidence")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_book():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(BOOK.glob("*.json"))}


def record(row):
    require(isinstance(row, dict), "expected a JSON object")
    key = slug(string(row, "id"))
    slug(string(row, "project"))
    rows = read_book()
    require(key not in rows, "choose a new id")
    if "transfer" in row:
        require("answers" in row, "transfer only from findings")
        string(row, "transfer")
    if "replaces" in row:
        old = rows.get(string(row, "replaces"))
        require("answers" not in row and old and "question" in old and old["project"] == row["project"],
                "replace only a question from this project")
    if "answers" in row:
        parent = rows.get(string(row, "answers"))
        require(parent and "question" in parent and parent["project"] == row["project"],
                "answer must belong to a question in the same project")
        require(not any(r.get("answers") == parent["id"] for r in rows.values()),
                "already answered, open a follow-up")
        require("question" not in row, "record follow-up questions separately")
        for field in ("observed", "decision", "limits", "reopen"):
            string(row, field)
        require(row.get("outcome") in ("supported", "refuted", "mixed", "inconclusive"),
                "specify outcome")
    else:
        for field in ("question", "why", "method", "prediction", "rival", "stop", "decision"):
            string(row, field)
        require(row.get("cost") in COST and row.get("value") in VALUE, "unknown cost or value")
        require(isinstance(row.get("ready"), bool), "set ready true or false")
    evidence = row.get("evidence")
    require(isinstance(evidence, list) and evidence and all(isinstance(p, str) for p in evidence),
            "supply local evidence paths")
    row = dict(row, hashes={p: fingerprint(p) for p in evidence},
               saved=datetime.now(timezone.utc).isoformat())
    BOOK.mkdir(parents=True, exist_ok=True)
    with (BOOK / (key + ".json")).open("x", encoding="utf-8") as file:
        json.dump(row, file, indent=2, ensure_ascii=False)
        file.write("\n")
    return key


def changed(row):
    for name, saved in row["hashes"].items():
        try:
            if fingerprint(name) == saved:
                continue
        except (ValueError, OSError):
            pass
        yield name


def survey(project, term="", ceiling="study"):
    rows = read_book()
    closed = {r[k] for r in rows.values() for k in ("answers", "replaces") if k in r}
    candidates, history, review = [], [], []
    for row in rows.values():
        if row["project"] != project:
            continue
        if row["id"] in closed:
            continue
        parent = rows.get(row.get("answers"))
        item = {k:v for k,v in row.items() if k != "hashes"}
        if parent:
            item.update(question=parent["question"], method=parent["method"])
        if term.casefold() not in json.dumps(item, ensure_ascii=False).casefold():
            continue
        stale = list(changed(row))
        if parent:
            stale.extend(changed(parent))
        if stale:
            review.append(dict(item, reason="changed evidence", changed=sorted(set(stale))))
        elif parent:
            history.append(item)
        elif not row["ready"] or COST.index(row["cost"]) > COST.index(ceiling):
            review.append(dict(item, reason="blocked or over budget"))
        else:
            candidates.append(item)
    candidates.sort(key=lambda r: (VALUE.index(r["value"]), COST.index(r["cost"]), r["id"]))
    return dict(next=candidates[0] if candidates else None, alternatives=candidates[1:],
                findings=history, review=review)


def methods(projects, term):
    """Return only deliberately distilled methods. Never join full project records."""
    return [dict(project=project, id=r["id"], method=r["transfer"])
            for project in projects for r in survey(project)["findings"]
            if "transfer" in r and term.casefold() in r["transfer"].casefold()]


# Expand decision vocabulary only against the public part of a card.
RELATED = (
    "cost price bill paying acquisition",
    "ambiguous ambiguity identical collisions merged",
    "handoff receiver consumer downstream",
    "fallback rescue backup",
    "duplicate repeated duplicates",
    "override defaulted omitted",
    "feedback question",
    "threshold quantization",
    "drift reversal",
    "ouroborus ouroboros",
    "socrares socrates",
)


def lookup(projects, query, limit=2, sources=()):
    """Return one ranked list, preserving the single-query API."""
    return lookup_many(projects, [query], limit, sources)[0]


def lookup_many(projects, queries, limit=2, sources=()):
    """Load cards once per batch. Evidence is verified anew for each query."""
    require(limit > 0, "use a positive limit")
    rows = read_book()
    sources = tuple(dict.fromkeys(sources))
    candidates = []
    for row in rows.values():
        if row["project"] in projects and "transfer" in row:
            terms = set(re.findall(r"[a-z]+", (row["id"] + " " + row["transfer"]).casefold()))
            candidates.append((row["id"], terms))
    return [_rank(rows, candidates, query, limit, sources) for query in queries]


def _rank(rows, candidates, query, limit, sources):
    words = set(re.findall(r"[a-z]+", query.casefold())) - set(
        "a an and are as at before by can do for from how i in is it of on or the to we what when with".split())
    groups = [set(line.split()) for line in RELATED]
    alternatives = {w: set().union(*(g for g in groups if w in g)) for w in words}
    ranked = []
    for key, terms in candidates:
        exact = len(words & terms)
        related = sum(bool(terms & alternatives[w]) for w in words - terms)
        if sources or exact or related:
            ranked.append((-exact, -related, key))
    hits = []
    covered = set()
    accepted = set()
    for exact_rank, related_rank, key in sorted(ranked):
        matches = {s for s in sources if key.startswith(s + "-") or key == s}
        if sources and not matches - covered:
            continue
        row = rows[key]
        if not sources and row["transfer"] in accepted:
            continue
        parent = rows.get(row["answers"])
        if not parent or parent["project"] != row["project"]:
            continue
        if any(changed(row)) or any(changed(parent)):
            continue
        accepted.add(row["transfer"])
        hits.append(dict(project=row["project"], id=key, method=row["transfer"],
                         outcome=row["outcome"]))
        if sources and not (exact_rank or related_rank):
            hits[-1]["match"] = "source only"
        covered.update(matches)
        if (sources and len(covered) == len(sources)) or (not sources and len(hits) == limit):
            break
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="action", required=True)
    cmd.add_parser("record", help="read one JSON card from stdin")
    cross = cmd.add_parser("methods", help="search reusable lessons in named projects")
    cross.add_argument("projects", nargs="+", type=slug)
    cross.add_argument("--term", default="")
    find = cmd.add_parser("lookup", help="find candidate controls by source or decision")
    find.add_argument("projects", nargs="+", type=slug)
    find.add_argument("--query", required=True, action="append",
                      help="repeat for an ordered batch of result lists")
    size = find.add_mutually_exclusive_group()
    size.add_argument("--limit", type=int, default=2)
    size.add_argument("--source", type=slug, action="append", default=[],
                      help="one candidate per named finding prefix, repeat for several")
    plan = cmd.add_parser("survey")
    plan.add_argument("project", type=slug)
    plan.add_argument("term", nargs="?", default="")
    plan.add_argument("--ceiling", choices=COST, default="study")
    args = parser.parse_args()
    if args.action == "record":
        output = {"saved": record(json.load(sys.stdin))}
    elif args.action == "methods":
        output = methods(args.projects, args.term)
    elif args.action == "lookup":
        batches = lookup_many(args.projects, args.query, args.limit, args.source)
        output = batches[0] if len(batches) == 1 else batches
    else:
        output = survey(args.project, args.term, args.ceiling)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
