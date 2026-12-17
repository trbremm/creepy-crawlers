"""Private, persistent observations. No commands, assignments or automatic repairs."""

import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from .catalog import NO_MATCH, ROOT


def location():
    if os.getenv("PANDORA_NEEDS_DB"):
        return Path(os.environ["PANDORA_NEEDS_DB"])
    try:
        base = Path(
            subprocess.check_output(
                ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                cwd=ROOT,
                stderr=subprocess.DEVNULL,
                text=True,
            ).strip()
        )
    except (OSError, subprocess.CalledProcessError):
        base = Path.home() / ".local" / "share"
    return base / "pandora" / "needs.sqlite3"


@contextmanager
def database(path=None):
    path = path or location()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS needs (
            id INTEGER PRIMARY KEY, goal TEXT, operation TEXT, state TEXT DEFAULT 'open',
            need TEXT DEFAULT '', evidence TEXT DEFAULT '', question TEXT DEFAULT '',
            test TEXT DEFAULT '', candidate TEXT DEFAULT '', UNIQUE(goal,operation));
        CREATE TABLE IF NOT EXISTS events (
            seq INTEGER PRIMARY KEY, id INTEGER, stamp REAL, kind TEXT, data TEXT,
            fingerprint TEXT UNIQUE);
        CREATE TABLE IF NOT EXISTS links (
            dependent INTEGER, prerequisite INTEGER, relation TEXT, reason TEXT,
            PRIMARY KEY(dependent,prerequisite,relation));
        """)
        yield db
    finally:
        db.close()


def event(db, key, kind, data, fingerprint=None):
    db.execute(
        "INSERT INTO events(id,stamp,kind,data,fingerprint) VALUES(?,?,?,?,?)",
        (key, time.time(), kind, json.dumps(data, allow_nan=False), fingerprint),
    )


def get(db, key):
    row = db.execute("SELECT * FROM needs WHERE id=?", (key,)).fetchone()
    if not row:
        raise ValueError("Unknown need")
    return dict(row)


def history(db, key):
    return [
        dict(row) | {"data": json.loads(row["data"])}
        for row in db.execute(
            "SELECT seq,stamp,kind,data FROM events WHERE id=? ORDER BY seq", (key,)
        )
    ]


def reachable(graph, start):
    found, stack = set(), [start]
    while stack:
        node = stack.pop()
        if node not in found:
            found.add(node)
            stack.extend(graph.get(node, ()))
    return found


def link(db, key, match):
    other, relation = match["related"], match["relation"]
    if not other:
        return
    a, b = (other, key) if relation == "enables" else (key, other)
    if relation == "shared":
        a, b = sorted((a, b))
    else:
        relation = "requires"
        graph = {}
        for x, y in db.execute(
            "SELECT dependent,prerequisite FROM links WHERE relation='requires'"
        ):
            graph.setdefault(x, []).append(y)
        if a in reachable(graph, b):
            event(db, key, "cycle rejected", match)
            return
    db.execute("INSERT OR REPLACE INTO links VALUES(?,?,?,?)", (a, b, relation, match["reason"]))


def overview(db):
    rows = {
        r["id"]: dict(r, links=[], attempts=0, revisit=False, cycle=False)
        for r in db.execute("SELECT * FROM needs")
    }
    graph = {}
    for edge in db.execute("SELECT * FROM links"):
        a, b = edge["dependent"], edge["prerequisite"]
        for k in (a, b):
            rows[k]["links"].append(dict(edge))
        graph.setdefault(b, []).append(a)
        if edge["relation"] == "shared":
            graph.setdefault(a, []).append(b)
    for k, kind, count in db.execute("SELECT id,kind,count(*) FROM events GROUP BY id,kind"):
        if kind == "attempt":
            rows[k]["attempts"] = count
        if kind == "cycle rejected":
            rows[k]["cycle"] = True
    for row in rows.values():
        k = row["id"]
        row["blocked"] = sum(rows[n]["state"] != "resolved" for n in reachable(graph, k) - {k})
        row["revisit"] = row["state"] != "resolved" and any(
            rows[n]["state"] == "resolved"
            and (edge["relation"] == "shared" or edge["dependent"] == k)
            for edge in row["links"]
            for n in (edge["dependent"], edge["prerequisite"])
            if n != k
        )
        row["priority"] = row["attempts"] + 2 * row["blocked"] + int(row["revisit"])
    return sorted(
        rows.values(),
        key=lambda r: (r["state"] in ("resolved", "dormant"), -r["priority"], r["id"]),
    )


def remember(db, obs, source="", key=None, fingerprint=None):
    goal, op = obs["goal"], obs.get("operation") or ""
    if not isinstance(goal, str) or not goal.strip() or not isinstance(op, str):
        raise ValueError("Invalid goal or operation")
    with db:
        db.execute("BEGIN IMMEDIATE")
        if key is not None:
            row = get(db, key)
            if (row["goal"], row["operation"]) != (goal, op):
                raise ValueError("Different original goal or operation")
        if (
            fingerprint
            and db.execute("SELECT 1 FROM events WHERE fingerprint=?", (fingerprint,)).fetchone()
        ):
            raise ValueError("This attempt is already recorded")
        db.execute("INSERT OR IGNORE INTO needs(goal,operation) VALUES(?,?)", (goal, op))
        key = db.execute(
            "SELECT id FROM needs WHERE goal=? AND operation=?", (goal, op)
        ).fetchone()[0]
        event(db, key, "attempt", {"observation": obs, "source": source}, fingerprint)
        db.execute(
            """UPDATE needs SET state=CASE WHEN state='dormant' THEN state ELSE 'open' END,
                   candidate='',need='',question='',test='',evidence='' WHERE id=?""",
            (key,),
        )
    return key


def defer(db, key):
    with db:
        if get(db, key)["state"] == "resolved":
            raise ValueError("Already resolved")
        db.execute("UPDATE needs SET state='dormant' WHERE id=?", (key,))
        event(db, key, "deferred", {})


def inspect_need(db, entries, key, ask=None, *, experimental=False):
    from . import hive
    from .introspection import compare, diagnose

    live_review = ask is None
    ask = ask or hive.consult
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = get(db, key)
        if row["state"] == "resolved":
            raise ValueError("Provide a fresh attempt to revisit a resolved need")
        log = history(db, key)
        attempt = next(x for x in reversed(log) if x["kind"] == "attempt")
        obs = attempt["data"]["observation"]
        db.execute("UPDATE needs SET state='investigating' WHERE id=?", (key,))
        event(db, key, "investigating", {"attempt": attempt["seq"]})
        version = db.execute("SELECT max(seq) FROM events WHERE id=?", (key,)).fetchone()[0]
    result = None
    try:
        result = diagnose(obs, ask)
        match = None
        state = "open"
        if result["status"] != "met":
            others = [m for m in overview(db) if m["id"] != key]
            for m in others:
                if m["state"] == "resolved":
                    for e in reversed(history(db, m["id"])):
                        if e["kind"] != "reflection" or not e["data"]["result"].get("need"):
                            continue
                        m["need"] = e["data"]["result"]["need"]
                        proposed = (e["data"].get("comparison") or {}).get("candidate")
                        if proposed:
                            m["proposed"] = proposed["name"]
                        break
            match = compare(entries, obs["goal"], result, others, ask, check_order=True)
            if experimental and not match["candidate"]:
                # A research lead is never evidence of a working supplier.
                match["research"] = compare(
                    entries, obs["goal"], result, [], ask, experimental=True
                )
            state = "investigating" if match["candidate"] else "seeking help"
        elif confirmed(obs, entries, log):
            state = "resolved"
        with db:
            db.execute("BEGIN IMMEDIATE")
            if (
                db.execute("SELECT max(seq) FROM events WHERE id=?", (key,)).fetchone()[0]
                != version
            ):
                raise ValueError("Need changed during reflection")
            event(
                db,
                key,
                "reflection",
                {
                    "model": hive.MODEL,
                    "attempt": attempt["seq"],
                    "result": result,
                    "comparison": match,
                    "state": state,
                },
            )
            if match:
                link(db, key, match)
            candidate = match["candidate"]["name"] if match and match["candidate"] else ""
            db.execute(
                """UPDATE needs SET state=?,need=?,evidence=?,question=?,test=?,candidate=?
                       WHERE id=?""",
                (
                    state,
                    result.get("need", ""),
                    result["evidence"]
                    + (
                        " · Model reports success. Independent check missing or failed."
                        if state == "open"
                        else ""
                    ),
                    result.get("question", ""),
                    result.get("test", ""),
                    candidate,
                    key,
                ),
            )
    except Exception as exc:
        with db:
            if (
                db.execute("SELECT max(seq) FROM events WHERE id=?", (key,)).fetchone()[0]
                == version
            ):
                db.execute("UPDATE needs SET state='open' WHERE id=?", (key,))
                event(
                    db, key, "review unavailable", {"error": str(exc)[:900], "reflection": result}
                )
        raise
    if live_review:
        from .vocabulary import observe, eligible
        if eligible(obs["goal"]):
            observe(result.get("question",""),"needs.review")
    return get(db, key)


def confirmed(obs, entries, log):
    """Require a repeatable lookup or a fixed target from the first record."""
    from . import hive

    if obs.get("operation") == "catalog lookup":
        from .catalog import reply

        _, choices = reply(entries, obs["goal"])
        return bool(choices and choices == obs["measurements"].get("matches"))
    attempts = [x for x in log if x["kind"] == "attempt"]
    target = attempts[0]["data"]["observation"].get("expected")
    if (
        isinstance(target, dict)
        and target
        and obs.get("expected") == target
        and obs["operation"] not in hive.PROJECTS
        and "error" not in obs
    ):
        actual = obs["measurements"]
        return all(
            k in actual
            and type(actual[k]) is type(v)
            and actual[k] == v
            and type(v) in (str, int, float, bool)
            for k, v in target.items()
        )
    return False


def import_run(db, entries, folder, key=None, ask=None):
    from .introspection import read_run

    folder = Path(folder).resolve()
    obs = read_run(folder)
    if not obs.get("operation") or obs["operation"] == "catalog lookup":
        raise ValueError("Expected a named run operation")
    previous = db.execute(
        "SELECT id FROM needs WHERE goal=? AND operation=?", (obs["goal"], obs["operation"])
    ).fetchone()
    if key is not None and (not previous or key != previous[0]):
        raise ValueError("Different original goal or operation")
    if previous:
        first = history(db, previous[0])
        if (folder / "request.json").stat().st_mtime <= first[-1]["stamp"]:
            raise ValueError("Revisit needs a fresh attempt after the last review")
    # Same observation from the same directory is never a second attempt.
    digest = hashlib.sha256(json.dumps([str(folder), obs], sort_keys=True).encode()).hexdigest()
    key = remember(db, obs, str(folder), key, digest)
    with db:
        event(
            db,
            key,
            "source",
            {
                "receipt_present": (folder / "verified.json").is_file(),
                "review_present": (folder / "review.json").is_file(),
                "replayed": False,
            },
        )
    return inspect_need(db, entries, key, ask)


def review(db, entries, key, ask=None, *, experimental=False):
    row = get(db, key)
    if row["operation"] == "catalog lookup":
        from .catalog import reply

        answer, choices = reply(entries, row["goal"])
        remember(
            db,
            {
                "goal": row["goal"],
                "operation": row["operation"],
                "attempt": "Repeat local search",
                "measurements": {"matches": choices, "answer": answer[:350]},
            },
            key=key,
        )
    return inspect_need(db, entries, key, ask, experimental=experimental)


def observe_search(message, answer):
    if answer != NO_MATCH and not answer.startswith("No matching workflow guides"):
        return
    try:
        with database() as db:
            return remember(
                db,
                {
                    "goal": message,
                    "operation": "catalog lookup",
                    "attempt": "Search the local catalog",
                    "measurements": {"matches": []},
                },
            )
    except (OSError, ValueError, sqlite3.Error) as exc:
        print("Pandora could not record the search:", exc, file=sys.stderr)


def run_observed(entries, opts):
    """Wrap the CLI outside the hashed experiment. Never mask its result."""
    from . import hive
    from .introspection import read_run

    folder = Path(opts.out)
    operation = getattr(opts, "operation", "grow")
    existed = folder.exists()
    error = None
    try:
        if opts.action == "grow":
            operation = hive.creature.target(opts.request)
        from . import vocabulary
        extra = {}
        if opts.action=="hive" and not opts.experiment:
            # Only advisory hive calls receive terms. Experiment prompts stay frozen.
            suffix = vocabulary.advisory(vocabulary.context(opts.request))
            def advisory(role, prompt):
                if suffix and not (folder/"vocabulary.json").exists():
                    hive.save(folder,"vocabulary",dict(append_to_each_prompt=suffix))
                result = hive.consult(role,prompt+suffix)
                if vocabulary.eligible(opts.request):
                    vocabulary.observe(result,"hive.reply")
                return result
            extra["ask"] = advisory
        hive.run(
            entries,
            operation,
            opts.request,
            folder,
            experiment=opts.action == "grow" or opts.experiment, **extra,
        )
    except Exception as exc:
        error = exc
        raise
    finally:
        if not existed and opts.request.strip():
            try:
                with database() as db:
                    if error is None:
                        record = import_run(db, entries, folder)
                        print(
                            "Pandora needs ·",
                            record["id"],
                            record["state"],
                            record["question"]
                            if record["state"] == "seeking help"
                            else record["candidate"],
                            file=sys.stderr,
                        )
                    else:
                        obs = (
                            read_run(folder)
                            if (folder / "request.json").is_file()
                            else {"goal": opts.request, "operation": operation, "measurements": {}}
                        )
                        obs["error"] = type(error).__name__
                        key = remember(db, obs, str(folder))
                        with db:
                            event(db, key, "external error", {"detail": str(error)[:1000]})
                            if "body adapter" in str(error):   # say what is missing instead of an empty need (kraken stress test, 12-16)
                                db.execute("UPDATE needs SET need=?, question=?, test=? WHERE id=?",
                                           ("body interface", "Which body card, shape and adapter would let Pandora grow this?",
                                            "A route that grows the body from its card and runs it with the hive disconnected", key))
                        print(
                            f"Recorded attempt #{key}. Run python -m pandora needs review {key}",
                            file=sys.stderr,
                        )
            except Exception as exc:  # noqa: BLE001 - keep the original experiment result
                print("Backlog review incomplete:", exc, file=sys.stderr)


def request_text(db, key):
    row = get(db, key)
    if row["state"] != "seeking help":
        raise ValueError("No current request for help. Review this need first.")
    attempts = [x["data"]["observation"] for x in history(db, key) if x["kind"] == "attempt"]
    attempts_text = dict.fromkeys(
        str(a.get("attempt") or a.get("error") or "No plan recorded") for a in attempts
    )
    related = [
        f"#{x[0]} {get(db, x[0])['goal']}"
        for x in db.execute(
            """SELECT CASE WHEN dependent=? THEN prerequisite
        ELSE dependent END FROM links WHERE dependent=? OR prerequisite=?""",
            (key, key, key),
        )
    ]
    return "\n".join(
        [
            row["question"],
            "Goal · " + row["goal"],
            "Tried · " + " / ".join(attempts_text),
            "Observed · " + row["evidence"],
            "Still missing · " + row["need"],
            "What would settle it · " + row["test"],
            "Attempts · " + str(len(attempts)),
            "Also relevant to · " + " / ".join(related) if related else "This goal remains open.",
        ]
    )


def report(db, key=None):
    rows = overview(db)
    if key is not None:
        get(db, key)
        rows = [r for r in rows if r["id"] == key]
    for row in rows:
        note = db.execute(
            "SELECT data FROM events WHERE id=? AND kind='promotion review' ORDER BY seq DESC LIMIT 1",
            (row["id"],),
        ).fetchone()
        if note:
            row["promotion"] = json.loads(note[0])["component"]
        if row["state"] == "seeking help":
            row["request"] = request_text(db, row["id"])
            latest = db.execute(
                "SELECT data FROM events WHERE id=? AND kind='reflection' ORDER BY seq DESC LIMIT 1",
                (row["id"],),
            ).fetchone()
            if latest:
                match = json.loads(latest[0]).get("comparison") or {}
                if match.get("order_check") and not match.get("candidate"):
                    row["unstable"] = True
                lead = match.get("research", {}).get("candidate")
                if lead:
                    row["lead"] = lead["name"]
        if key is not None:
            row["history"] = history(db, key)
            from .vocabulary import attach
            attach(row,row["goal"])
    return rows


def recommend(db, entries, key, component, proof):
    """Store an operator's evidence for review. Never change the inventory."""
    row = get(db, key)
    reg = entries.registry
    card = reg.cards.get(component)
    if not card or card["area"] != "shelf":
        raise ValueError("Choose a shelf component")
    events = history(db, key)
    nominations = set()
    for e in events:
        if e["kind"] == "reflection":
            comparison = e["data"].get("comparison") or {}
            choice = comparison.get("candidate") or {}
            if reg.owners.get(choice.get("name")) == component:
                nominations.add(e["data"]["attempt"])
    if len(nominations) < 2 or row["state"] != "resolved":
        raise ValueError("Require repeated nominations on separate attempts and a resolved need")
    if (
        not isinstance(proof, dict)
        or proof.get("goal") != row["goal"]
        or proof.get("component") != component
        or not all(
            isinstance(proof.get(k), str) and proof[k].strip()
            for k in ("fresh", "disconnected", "restored", "simpler", "integrated")
        )
    ):
        raise ValueError("Supply the matching goal, component and all five evidence references")
    with db:
        event(
            db,
            key,
            "promotion review",
            {
                "component": component,
                "attempts": sorted(nominations),
                "operator_supplied": proof,
                "status": "Pending owner review",
            },
        )


def arguments(sub):
    parser = sub.add_parser("needs", help="local developmental backlog")
    actions = parser.add_subparsers(dest="task")
    from .development import arguments as development_arguments
    development_arguments(actions)
    proposal = actions.add_parser(
        "recommend", help="attach external comparisons for owner review only"
    )
    proposal.add_argument("id", type=int)
    proposal.add_argument("component")
    proposal.add_argument("evidence", type=Path)
    for action in ("show", "help", "defer", "revisit", "review", "reflect"):
        p = actions.add_parser(action)
        if action == "review":
            p.add_argument("id", type=int, nargs="?")
            p.add_argument(
                "--research",
                action="store_true",
                help="also look for experimental leads if no supplier is nominated",
            )
        elif action != "reflect":
            p.add_argument("id", type=int)
        if action in ("reflect", "revisit"):
            p.add_argument("folder")


def command(entries, opts):
    if opts.task in ("experiment", "develop", "verify-development", "capabilities", "indicator"):
        from .development import command as development_command
        return development_command(opts)
    with database() as db:
        task = opts.task
        key = getattr(opts, "id", None)
        if task == "recommend":
            recommend(db, entries, key, opts.component, json.loads(opts.evidence.read_bytes()))
        if task == "help":
            print(request_text(db, key))
            return 0
        if task == "defer":
            defer(db, key)
        if task in ("reflect", "revisit"):
            key = import_run(db, entries, opts.folder, key)["id"]
        if task == "review":
            keys = (
                [key]
                if key is not None
                else [r["id"] for r in overview(db) if r["state"] not in ("resolved", "dormant")]
            )
            errors = []
            for k in keys:
                try:
                    review(db, entries, k, experimental=opts.research)
                except (
                    OSError,
                    ValueError,
                    TypeError,
                    RuntimeError,
                    sqlite3.Error,
                    subprocess.SubprocessError,
                ) as exc:
                    errors.append(f"#{k} {exc}")
            if errors:
                raise ValueError("\n".join(errors))
        if task == "show":
            print(json.dumps(report(db, key)[0], indent=2))
        else:
            rows = report(db, key)
            for row in rows:
                print(
                    f"#{row['id']} · {row['state']} · {row['attempts']} attempts · "
                    f"{row['blocked']} linked · {row['goal']}"
                )
                print(
                    row.get("request") or row["candidate"] or row["evidence"] or "Awaiting review"
                )
                if row["cycle"]:
                    print("Circular dependency rejected. See history.")
                if row.get("unstable"):
                    print("Supplier changed with menu order. Request remains open.")
                if row.get("lead"):
                    print("Experimental lead only · " + row["lead"])
                if row.get("promotion"):
                    print("Owner review requested · " + row["promotion"])
                if row["revisit"]:
                    print("Related need resolved. Retry the original goal.")
            if not rows:
                print("No recorded needs.")
        return 0
