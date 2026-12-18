"""Offline workbench experience. Keep observations outside pure catalog replay."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

from . import needs
from .catalog import NO_MATCH, SUGGESTION, catalog, reply
from .learn import normalize, replay


def address(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=True).encode()).hexdigest()


@contextmanager
def store():
    with needs.database() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS research (
                key TEXT PRIMARY KEY, card TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS transfers (
                key TEXT, outcome TEXT, cues TEXT, PRIMARY KEY(key,outcome,cues));
            CREATE TABLE IF NOT EXISTS practice (
                channel TEXT, subject TEXT, outcome TEXT, n INTEGER NOT NULL,
                PRIMARY KEY(channel,subject,outcome));
            CREATE TABLE IF NOT EXISTS corrections (
                phrase TEXT PRIMARY KEY, operation TEXT NOT NULL);
        """)
        with db:
            yield db


def count(db, channel, subject, outcome):
    db.execute("""INSERT INTO practice VALUES(?,?,?,1)
                  ON CONFLICT(channel,subject,outcome) DO UPDATE SET n=n+1""",
               (channel, subject, outcome))


def enabled():
    return os.environ.get("PANDORA_GROWTH", "1") != "0"


def note(channel, subject, outcome):
    if enabled():
        try:
            with store() as db:
                count(db, channel, subject, outcome)
        except (OSError, sqlite3.Error) as exc:
            print("Pandora could not record practice:", exc, file=sys.stderr)


def run(action, dispatch):
    """Only a parsed command name and process status. No arguments or output."""
    outcome = "error"
    try:
        code = dispatch()
        outcome = "error" if code else "completed"
        return code
    except SystemExit as exc:
        outcome = "error" if exc.code else "completed"
        raise
    finally:
        note("command", action, outcome)


def selected(text, previous):
    if text in previous:
        return text
    match = re.fullmatch(r"(?:show |open |read )?([1-8])", text.casefold())
    if match and int(match[1]) <= len(previous):
        return previous[int(match[1])-1]


def menu(choices):
    # Numbering can change between sessions. A different set needs fresh evidence.
    return address(sorted(choices))


def interact(entries, message, previous=()):
    """Consult the real supplier first. Hints never reorder choices or run tools."""
    if not enabled():
        return reply(entries, message, previous)
    key = address(normalize(message))
    try:
        answer, choices = reply(entries, message, previous)
    except Exception:
        note("question", key, "error")
        raise
    miss = answer == NO_MATCH or answer.startswith("No matching workflow guides")
    outcome = "miss" if miss else "suggestion" if answer.startswith(SUGGESTION) else "answered"
    try:
        with store() as db:
            if answer == NO_MATCH:
                row = db.execute("SELECT operation FROM corrections WHERE phrase=?", (key,)).fetchone()
                if row:
                    try:
                        routes = replay(entries, [[message, row[0]]])
                        answer, choices = reply(entries, message, previous, routes=routes)
                        outcome = "recalled"
                    except (KeyError, ValueError, OSError):
                        outcome = "stale"
            item = selected(message.strip(), previous)
            if item and item in entries:
                count(db, "selection", menu(previous), address(item))
            if len(choices) > 1:
                votes = dict(db.execute(
                    "SELECT outcome,n FROM practice WHERE channel='selection' AND subject=?",
                    (menu(choices),)))
                scores = [votes.get(address(name), 0) for name in choices]
                best = max(scores)
                if best and scores.count(best) == 1:
                    i = scores.index(best)
                    answer += f"\nPreviously chosen here: {i+1} ({choices[i]})."
            count(db, "question", key, outcome)
    except (OSError, sqlite3.Error) as exc:
        print("Pandora could not use practice:", exc, file=sys.stderr)
    return answer, choices


def teach(entries, phrase, operation):
    routes = replay(entries, [[phrase, operation]])
    normalized = normalize(phrase)
    key, target = address(normalized), routes[normalized]
    with store() as db:
        db.execute("BEGIN IMMEDIATE")
        old = db.execute("SELECT operation FROM corrections WHERE phrase=?", (key,)).fetchone()
        if old and old[0] != target:
            raise ValueError("Conflicting correction. Forget the old mapping explicitly first.")
        db.execute("INSERT OR IGNORE INTO corrections VALUES(?,?)", (key, target))
        count(db, "review", key, "taught")
    return target


def report():
    with store() as db:
        return dict(
            indexed_revisions=db.execute("SELECT count(*) FROM research").fetchone()[0],
            transfers=dict(db.execute("SELECT outcome,count(*) FROM transfers GROUP BY outcome")),
            totals=[dict(row) for row in db.execute("""
                SELECT channel,outcome,sum(n) AS n FROM practice WHERE channel!='selection'
                GROUP BY channel,outcome ORDER BY channel,outcome""")],
            selections=db.execute("SELECT coalesce(sum(n),0) FROM practice WHERE channel='selection'").fetchone()[0],
            corrections=db.execute("SELECT count(*) FROM corrections").fetchone()[0],
            blockers=[dict(row) for row in db.execute("""
                SELECT needs.id, count(*) AS attempts FROM needs JOIN events USING(id)
                WHERE operation='local development' AND state='open' AND kind='attempt'
                GROUP BY needs.id ORDER BY attempts DESC, needs.id DESC LIMIT 10""")],
            commands_needing_attention=[dict(row) for row in db.execute("""
                SELECT subject AS command, n AS failures FROM practice
                WHERE channel='command' AND outcome='error' ORDER BY n DESC,subject LIMIT 10""")],
            open_needs=[dict(row) for row in db.execute("""
                SELECT needs.id, count(*) AS attempts FROM needs JOIN events USING(id)
                WHERE state='open' AND kind='attempt' GROUP BY needs.id
                ORDER BY attempts DESC, needs.id DESC LIMIT 10""")])


def cases():
    return json.loads(Path(__file__).with_name("growth_cases.json").read_text(encoding="utf8"))


def brief(question):
    """Match only public local cases. Never interpret stored text as instructions."""
    terms = set(re.findall(r"\w{4,}", question.casefold()))
    ranked = []
    for case in cases():
        words = set(re.findall(r"\w{4,}", " ".join(case.values()).casefold()))
        overlap = sorted(terms & words)
        if overlap:
            ranked.append(dict(case, matched=overlap))
    return sorted(ranked, key=lambda row: -len(row["matched"]))[:3]


def work_brief(question):
    """Expose recurring gaps without storing the task text or claiming a success."""
    from . import exchange
    local, research = brief(question), exchange.recall(question)
    result = dict(local_cases=local, research=research)
    if enabled() and question.strip():
        key = address(normalize(question))
        with store() as db:
            outcome = "candidate" if local or research else "no_match"
            count(db, "brief", key, outcome)
            misses = db.execute("SELECT n FROM practice WHERE channel='brief' AND "
                                "subject=? AND outcome='no_match'", (key,)).fetchone()
        result["search"] = dict(outcome=outcome, misses=misses[0] if misses else 0)
        if misses and misses[0] >= 2:
            result["search"]["next_check"] = (
                "Replay the original task before crediting this candidate." if local or research else
                "Repeated gap. Identify the missing operation and test a local replacement.")
    return result


def check():
    """Only run this repository's fixed offline suite, never commands from memory."""
    import unittest
    from . import test_growth

    records = cases()
    validate(records, test_growth.Practice)
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_growth)
    result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful() or result.skipped or result.testsRun < 1:
        return 1
    print("Replayed", len(records), "local improvements")
    return 0


def validate(cases, suite):
    if not isinstance(cases, list) or not cases:
        raise ValueError("Missing growth cases")
    seen = set()
    for c in cases:
        if (not isinstance(c, dict) or set(c) !=
                {"goal", "tried", "scaffold", "replacement", "test", "control", "limit"}
                or not all(isinstance(s, str) and s.strip() for s in c.values())
                or c["goal"] in seen or c["test"] == c["control"]
                or any(not name.startswith("test_") or not callable(getattr(suite, name, None))
                       for name in (c["test"], c["control"]))):
            raise ValueError("Expected distinct goal, local attempt, scaffold, replacement, "
                             "two separate replay checks and remaining limit")
        seen.add(c["goal"])


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m pandora growth", description=__doc__)
    sub = p.add_subparsers(dest="action")
    from . import exchange
    sub.add_parser("report")
    sub.add_parser("index", help="Share this public shipping catalog with local worktrees")
    r = sub.add_parser("review", help="Report a tested transfer to another task")
    r.add_argument("key")
    r.add_argument("outcome", choices=exchange.OUTCOMES)
    r.add_argument("task", help="Sanitized description of the new task")
    sub.add_parser("brief").add_argument("question")
    sub.add_parser("check", help="Replay documented local improvements and controls")
    t = sub.add_parser("teach")
    t.add_argument("phrase")
    t.add_argument("operation")
    sub.add_parser("forget").add_argument("phrase")
    o = sub.add_parser("obstacle")
    for field in ("goal", "tried", "scaffold", "test"):
        o.add_argument(field)
    args = p.parse_args(argv)
    if args.action == "check":
        return check()
    if not enabled():
        p.error("Practice disabled by PANDORA_GROWTH=0")
    if args.action == "brief":
        result = work_brief(args.question)
        print(json.dumps(dict(result, practice=report()), indent=2))
    elif args.action == "index":
        print(exchange.sync(), "public experiment revisions scanned")
    elif args.action == "review":
        try:
            exchange.review(args.key, args.outcome, args.task)
        except ValueError as exc:
            p.error(str(exc))
    elif args.action == "teach":
        print(teach(catalog(), args.phrase, args.operation))
    elif args.action == "forget":
        with store() as db:
            print(db.execute("DELETE FROM corrections WHERE phrase=?",
                             (address(normalize(args.phrase)),)).rowcount)
    elif args.action == "obstacle":
        if not all(s.strip() for s in (args.goal, args.tried, args.scaffold, args.test)):
            p.error("Name the goal, local attempt, scaffold and replacement test.")
        with needs.database() as db:
            print(needs.remember(db, dict(goal=args.goal, operation="local development",
                  attempt=args.tried, scaffold=args.scaffold, test=args.test), source="growth"))
    else:
        print(json.dumps(report(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
