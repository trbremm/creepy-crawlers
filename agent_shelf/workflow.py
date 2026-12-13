"""Local workflow pilot. Run from the repository root. No model calls."""
import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import time
import uuid
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def usage(path, root, start, end, during=False):
    with path.open(encoding="utf-8") as stream:
        meta = json.loads(next(stream))["payload"]
        if Path(meta["cwd"]) != root or (not during and not start <= stamp(meta["timestamp"]) < end):
            return None
        role = meta.get("thread_source") or "main"
        previous = None
        baseline = Counter()
        calls = 0
        partial = 0
        for line in stream:
            if '"token_count"' not in line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                partial += 1
                continue
            p = event["payload"]
            if event["type"] != "event_msg" or p.get("type") != "token_count" or not p.get("info"):
                continue
            u = p["info"]["total_token_usage"]
            if during:
                time = stamp(event["timestamp"])
                if time >= end:
                    break
                if time < start:
                    baseline = Counter(u)
                    previous = u
                    continue
            if previous == u:
                continue
            if previous and any(u[k] < previous[k] for k in ("input_tokens", "cached_input_tokens", "output_tokens")):
                raise ValueError("counter reset, inspect session locally")
            calls += 1
            previous = u
            if calls == 1:
                first = u["input_tokens"] - u["cached_input_tokens"] - baseline["input_tokens"] + baseline["cached_input_tokens"]
        if during and not calls:
            return None
        if previous is None:
            return meta["id"], role, Counter(unmetered=1, partial=partial)
        previous = Counter(previous)
        previous.subtract(baseline)
        cached = previous["cached_input_tokens"]
        return meta["id"], role, Counter(
            sessions=1, updates=calls, cached=cached,
            uncached=previous["input_tokens"] - cached, output=previous["output_tokens"],
            reasoning_within_output=previous.get("reasoning_output_tokens", 0),
            first_uncached=first, partial=partial)


def stamp(value):
    d = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if d.tzinfo is None:
        raise ValueError("supply a timezone offset")
    return d


def audit(folder, root, start, end, during=False):
    groups = defaultdict(Counter)
    seen = set()
    for path in sorted(folder.glob("rollout-*.jsonl")):
        if not path.stat().st_size:
            continue
        row = usage(path, root, start, end, during)
        if row:
            key, role, counts = row
            if key in seen:
                raise ValueError("duplicate session")
            seen.add(key)
            groups[role].update(counts)
    return dict(groups)


def select(path, queries, root):
    path = path.resolve()
    if not path.is_relative_to(root / "log") or path.suffix != ".md":
        raise ValueError("use a project log Markdown file")
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    hits = {}
    missing = []
    for query in queries:
        found = [i for i, line in enumerate(lines, 1) if query.strip() and query.casefold() in line.casefold()]
        if not found:
            missing.append(query)
        for i in found:
            hits[i] = lines[i-1]
    return {"source": path.relative_to(root).as_posix(), "lines": dict(sorted(hits.items())),
            "missing": missing}


def ledger(location=None):
    if location is None:
        common = subprocess.check_output(["git", "rev-parse", "--path-format=absolute",
                                          "--git-common-dir"], text=True).strip()
        folder = Path(common) / "lab"
        folder.mkdir(exist_ok=True)
        location = folder / "workflow.sqlite3"
    db = sqlite3.connect(location, timeout=10)
    db.execute("""CREATE TABLE IF NOT EXISTS reads
        (id TEXT PRIMARY KEY, job TEXT, reader TEXT, hashes TEXT, sources INTEGER,
         reused INTEGER, missing INTEGER, serial_chars INTEGER, sent_chars INTEGER,
         elapsed_ms INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return db


def packet(db, root, requests, job, reuse=None, reader=None):
    """Only suppress lines explicitly acknowledged by this reader."""
    start = time.monotonic()
    prior = {}
    if reuse:
        row = db.execute("SELECT hashes FROM reads WHERE id=? AND job=? AND reader=?",
                         (reuse, job, reader)).fetchone()
        if not reader or not row:
            raise ValueError("unknown receipt, job or reader. Rerun without --reuse")
        prior = json.loads(row[0])
    groups = defaultdict(list)
    for path, *terms in requests:
        if not terms:
            raise ValueError("each --get needs a file and at least one literal")
        groups[(root / path).resolve()].extend(terms)
    ticket = uuid.uuid4().hex[:16]
    result = {"receipt": ticket, "records": []}
    hashes = {}
    reused = missing = serial = 0
    for path, terms in groups.items():
        record = select(path, list(dict.fromkeys(terms)), root)
        serial += len(json.dumps(record, indent=2))
        missing += len(record["missing"])
        refs = []
        for n, line in list(record["lines"].items()):
            key = f"{record['source']}:{n}"
            digest = hashlib.sha256(line.encode()).hexdigest()
            hashes[key] = digest
            if prior.get(key) == digest:
                refs.append(n)
                del record["lines"][n]
                reused += 1
        if refs:
            record["unchanged"] = refs
        result["records"].append(record)
    body = json.dumps(result, separators=(",", ":"))
    with db:
        if (db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='comparisons'").fetchone()
                and db.execute("SELECT 1 FROM comparisons WHERE job=?", (job,)).fetchone()):
            raise ValueError("job already settled. Use a fresh job key")
        db.execute("""INSERT INTO reads
            (id,job,reader,hashes,sources,reused,missing,serial_chars,sent_chars,elapsed_ms)
            VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (ticket, job, reader, json.dumps(hashes), len(groups), reused, missing,
             serial, len(body), round(1000*(time.monotonic()-start))))
    return body


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    meter = sub.add_parser("audit", help="session starts on one local calendar day")
    meter.add_argument("start", type=stamp)
    meter.add_argument("end", type=stamp, help="exclusive")
    meter.add_argument("--during", action="store_true", help="count updates in window, including earlier starts in same day folder")
    read = sub.add_parser("read", help="union of literal matches with source lines")
    read.add_argument("record", type=Path)
    read.add_argument("terms", nargs="+")
    batch = sub.add_parser("batch", help="group independent log reads in one response")
    batch.add_argument("job", help="assignment key")
    batch.add_argument("--get", action="append", nargs="+", required=True, metavar="FILE_OR_TERM")
    batch.add_argument("--reuse", help="previous receipt still visible in this context")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.action == "batch":
        try:
            print(packet(ledger(), root, args.get, args.job, args.reuse, os.getenv("CODEX_THREAD_ID")))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        raise SystemExit
    if args.action == "audit":
        a, b = args.start.astimezone(), args.end.astimezone()
        if a.date() != b.date() or b <= a:
            parser.error("use increasing times within one local day")
        folder = Path.home() / ".codex/sessions" / a.strftime("%Y/%m/%d")
        result = audit(folder, root, a, b, args.during)
        if not result:
            parser.error("no matching worktree sessions")
    else:
        result = select(args.record, args.terms, root)
    print(json.dumps(result, indent=2))
