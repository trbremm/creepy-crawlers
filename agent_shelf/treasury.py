"""Local accounting for the evidence batching change. No prices assumed."""
import argparse
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

if __package__:
    from .workflow import ledger, stamp, usage
else:
    from workflow import ledger, stamp, usage


FIELDS = ("cached", "uncached", "output")


def setup(db):
    db.execute("""CREATE TABLE IF NOT EXISTS charges
        (job TEXT PRIMARY KEY, session TEXT, turn TEXT UNIQUE, cost TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS comparisons
        (job TEXT PRIMARY KEY, serial TEXT, batch TEXT, outcome TEXT,
         evidence TEXT UNIQUE, created TEXT DEFAULT CURRENT_TIMESTAMP)""")


def boundaries(path):
    with path.open(encoding="utf8") as stream:
        for line in stream:
            if '"task_started"' not in line and '"task_complete"' not in line:
                continue
            event = json.loads(line)
            p = event["payload"]
            if event["type"] == "event_msg" and p.get("type") in ("task_started", "task_complete"):
                yield p["turn_id"], p["type"], stamp(event["timestamp"])


def charge(db, job):
    thread = os.environ["CODEX_THREAD_ID"]
    home = Path.home() / ".codex/sessions"
    path, = home.glob(f"*/*/*/rollout-*-{thread}.jsonl")
    turn, kind, _ = list(boundaries(path))[-1]
    if kind != "task_started":
        raise ValueError("register a charge during the implementation turn")
    with db:
        if db.execute("SELECT 1 FROM comparisons WHERE job=?", (job,)).fetchone():
            raise ValueError("job already credited")
        db.execute("INSERT INTO charges VALUES(?,?,?,NULL)", (job, str(path), turn))


def measure(path, turn):
    """Meter one turn and descendants launched during it in the same worktree."""
    events = [(kind, t) for key, kind, t in boundaries(path) if key == turn]
    if not events or events[0][0] != "task_started":
        raise ValueError("missing start counter boundary")
    start = events[0][1]
    complete = events[-1][0] == "task_complete"
    end = events[-1][1] if complete else datetime.now(timezone.utc)
    with path.open(encoding="utf8") as stream:
        parent = json.loads(next(stream))["payload"]
    root = Path(parent["cwd"])
    paths = {parent["id"]: path}
    folder = path.parents[3]
    day = start.astimezone().date()
    while day <= end.astimezone().date():
        for file in sorted((folder / day.strftime("%Y/%m/%d")).glob("rollout-*.jsonl")):
            if not file.stat().st_size:
                continue
            with file.open(encoding="utf8") as stream:
                m = json.loads(next(stream))["payload"]
            if (m.get("parent_thread_id") in paths and Path(m["cwd"]) == root
                    and start <= stamp(m["timestamp"]) < end):
                paths[m["id"]] = file
        day = day.fromordinal(day.toordinal()+1)
    total = Counter()
    for file in paths.values():
        row = usage(file, root, start, end, True)
        if not row or row[2]["partial"]:
            complete = False
            continue
        total.update(row[2])
    return {k: total[k] for k in FIELDS}, complete


def settle(db, job, serial, batch, outcome, evidence):
    if outcome not in ("pass", "fail", "unmatched"):
        raise ValueError("unknown outcome")
    if outcome == "unmatched":
        serial = batch = [0,0,0]
    elif any(len(v) != 3 or min(v) < 0 or not sum(v) for v in (serial, batch)):
        raise ValueError("require two measured nonnegative token triples")
    if db.execute("SELECT 1 FROM charges WHERE job=?", (job,)).fetchone():
        raise ValueError("development trials cannot earn credit")
    if not db.execute("SELECT 1 FROM reads WHERE job=?", (job,)).fetchone():
        raise ValueError("no batch receipt for job")
    with db:
        db.execute("INSERT INTO comparisons(job,serial,batch,outcome,evidence) VALUES(?,?,?,?,?)",
                   (job, json.dumps(serial), json.dumps(batch), outcome, evidence))


def status(db):
    debit, savings = Counter(), Counter()
    pending, paused = [], []
    for job, file, turn, cost in db.execute("SELECT * FROM charges").fetchall():
        if cost:
            debit.update(json.loads(cost))
            continue
        try:
            counts, final = measure(Path(file), turn)
        except (OSError, ValueError):
            counts, final = {}, False
        debit.update(counts)
        if final:
            with db:
                db.execute("UPDATE charges SET cost=? WHERE turn=?", (json.dumps(counts), turn))
        else:
            pending.append(job)
    pairs = unmatched = 0
    for job, old, new, result in db.execute("SELECT job,serial,batch,outcome FROM comparisons"):
        if result == "unmatched":
            unmatched += 1
            continue
        before, after = json.loads(old), json.loads(new)
        if result == "pass":
            pairs += 1
            savings.update(dict(zip(FIELDS, before)))
        if result != "pass" or sum(after) >= sum(before) or sum(after[1:]) >= sum(before[1:]):
            paused.append(job)
        savings.subtract(dict(zip(FIELDS, after)))
    balance = {k: savings[k]-debit[k] for k in FIELDS}
    rows = db.execute("""SELECT job,count(*),sum(sources),sum(reused),sum(missing),
        sum(serial_chars-sent_chars),sum(elapsed_ms) FROM reads GROUP BY job""").fetchall()
    unreviewed = [row[0] for row in rows if not db.execute(
        "SELECT job FROM charges WHERE job=? UNION SELECT job FROM comparisons WHERE job=?",
        (row[0], row[0])).fetchone()]
    return dict(cost=dict(debit), pending_cost=pending, verified_pairs=pairs, unmatched=unmatched,
                measured_savings=dict(savings), net=balance, pause=paused,
                token_payback=bool(debit and pairs and not pending and not paused
                                   and not unreviewed and min(balance.values()) >= 0),
                unreviewed=unreviewed,
                totals=dict(zip(("batches","sources","reused","missing","chars_avoided","read_ms"),
                                map(sum, zip(*(r[1:] for r in rows))))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("status")
    actions.add_parser("charge").add_argument("job")
    skip = actions.add_parser("unmatched")
    skip.add_argument("job")
    skip.add_argument("evidence", type=Path)
    pair = actions.add_parser("settle")
    pair.add_argument("job")
    pair.add_argument("outcome", choices=("pass","fail"))
    pair.add_argument("evidence", type=Path)
    for name in ("--serial","--batch"):
        pair.add_argument(name, nargs=3, type=int, required=True, metavar=("CACHED","UNCACHED","OUTPUT"))
    a = parser.parse_args()
    db = ledger()
    setup(db)
    if a.action == "charge":
        charge(db, a.job)
    if a.action in ("settle", "unmatched"):
        file = a.evidence.resolve()
        if not file.is_file() or file.suffix != ".md" or not file.is_relative_to(Path.cwd()/"log"):
            parser.error("supply the reviewed evidence log")
        settle(db, a.job, getattr(a,"serial",None), getattr(a,"batch",None),
               getattr(a,"outcome","unmatched"), file.relative_to(Path.cwd()).as_posix())
    print(json.dumps(status(db)))
