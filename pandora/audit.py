"""Bounded comparisons for the terminal. No model calls, device access or user memory."""

import json
from pathlib import Path
from unittest.mock import patch

from .catalog import ROOT, reply, search

SNAPSHOT = Path(__file__).with_name("results") / "anatomy.json"
MODES = ("present", "disconnected", "replacement", "restored")


def probe(entries, key, mode):
    """Return what the downstream reader can observe in this condition."""
    full = mode in ("present", "restored")
    simple = mode == "replacement"
    if key in ("einstein", "catalog", "steampunk"):
        from copy import copy

        from .einstein import spread
        from .steampunk import SearchIndex

        local = copy(entries)
        local.search_index = SearchIndex(entries) if key == "steampunk" and full else None
        result = {}
        for word in ("fly", "tree"):
            if key == "catalog" and not full:
                hits = [e for e in entries.values() if e.name == word] if simple else []
            elif key == "einstein" and not full:

                def rank(hits, n):
                    return spread(hits, n, flat=True) if simple else (hits, {})

                with patch("pandora.einstein.spread", rank):
                    hits = search(local, word, "script")
            else:
                hits = search(local, word, "script")
            result[word] = {
                "total": len(hits),
                "page": [e.name for e in hits[:8]],
                "folders": len({e.path.rpartition("/")[0] for e in hits[:8]}),
            }
        return result
    if key == "learn":
        from .learn import replay

        request = "inspect runtime backends"
        routes = replay(entries, [[request, "pandora.it"]]) if full else {}
        return [
            reply(entries, q, routes=routes)[1]
            if not simple
            else (["pandora/it.py"] if q == request else [])
            for q in (request, "Inspect runtime backends?")
        ]
    if key == "language":
        q = "What can this machine run?"
        if full:
            return "Project IT" in reply(entries, q)[0]
        if simple:
            return q in entries
        with patch("pandora.language.route", return_value=None):
            return "Project IT" in reply(entries, q)[0]
    if key == "it":
        from .it import dependencies, report

        info = report() if full else dependencies() if simple else {}
        return {
            "metadata": len(info.get("optional_packages", {})),
            "runtime checks listed": len(info.get("checks", {})),
        }
    if key == "registry":
        from .registry import bind

        if full:
            return bind(entries, "check", "neural", "audit")["port"]["source"]
        return entries["check"].path if simple and "check" in entries else None
    if key in ("mirror", "freud", "levels"):
        from .freud import monitor
        from .levels import levels

        if key == "levels":
            if full:
                row = levels(entries, "check", "010")
            else:
                row = entries.registry.record("check") if simple else {}
            return {"ports": len(row.get("ports", {})), "actions": row.get("volume_actions", {})}
        if key == "mirror":
            row = levels(entries, "check", "010", screen=not full)
            return list(row["mirror"]["ports"]) if full else list(row["ports"]) if simple else []
        if full:
            with monitor() as events:
                row = levels(entries, "check", "010")
        else:
            row = levels(entries, "check", "010")
            events = [row["case"]["placed"]] if simple else []
        return {
            "action": row["case"]["placed"]["action"],
            "records": len(events),
            "slots": sum("slots" in e for e in events),
        }
    if key == "ego":
        from .ego import plan
        from .levels import compare

        result = []
        for price in (2, 3):
            if full:
                data = plan(entries, "check", "011", price)
                result.append([data["checks"], data.get("mismatches", [])])
            elif simple:
                case = compare("011")
                result.append(
                    [1, [k for k in ("placed", "shared") if case[k] != case["reference"]]]
                )
            else:
                result.append([0, []])
        return result
    if key == "synthesis":
        from .synthesis import expand, solve

        if full:
            tree = solve("f(x)", "[1] -> 3\n[2] -> 4\n[5] -> 7").tree
            return expand(tree, [9])
        return {1: 3, 2: 4, 5: 7}.get(9) if simple else None
    if key in ("frankenbolt", "drfrankenstein"):
        from volumes import artifacts

        from .bolt import compile_goal

        if full:
            plans = ("reach", "patrol") if key == "frankenbolt" else ("reach",)
            boards = [
                compile_goal({"goal": p, "distance": 20, "period": 8, "power": 12}) for p in plans
            ]
            for board in boards:
                artifacts.verify(board)
            return [b["sha256"] for b in boards]
        if simple:
            return list(artifacts.read(ROOT / "volumes/robots/bolt_direct.json").keys())
        return []
    if key == "needs":
        from .needs import database, overview, remember

        obs = {"goal": "Count three", "operation": "counter", "measurements": {"count": 2}}
        if full:
            with database(Path(":memory:")) as db:
                for _ in range(2):
                    remember(db, obs)
                rows = overview(db)
                return [len(rows), rows[0]["attempts"]]
        return [1, 1] if simple else [0, 0]
    if key == "introspection":
        from .introspection import shortlist

        goal = "Inspect this runtime"
        if full:
            return [c["name"] for c in shortlist(entries, goal, "compute capabilities", [])]
        return [e.name for e in search(entries, goal)] if simple else []
    if key == "hive":
        from .hive import selection
        from .introspection import read_run

        recorded = read_run(ROOT / "biped/results/pandora_growth_02")["attempt"]
        answer = recorded if full else "pressure" if simple else ""
        try:
            return selection(answer, ("pressure", "motion"))
        except ValueError:
            return "stopped"
    raise ValueError("No isolated comparison")


# Label, comparison and interpretation. Labels describe only the supplied fixture.
TESTS = {
    "learn": ("beneficial", "Recall two wordings of a taught route against an exact dictionary."),
    "catalog": ("indispensable", "Find fly and tree scripts against exact names."),
    "language": ("beneficial", "Route an indirect runtime question against exact names."),
    "registry": ("specialised", "Recover the check reader source against a filename lookup."),
    "einstein": (
        "specialised",
        "Compare first pages with ordinary ordering and flat spacing. Diversity does not measure comprehension.",
    ),
    "steampunk": ("equivalent", "Compare indexed and plain ordering. This does not measure speed."),
    "it": (
        "specialised",
        "List runtime checks against dependency metadata. No runtime probes launched.",
    ),
    "freud": ("observational", "Compare monitored, unmonitored and final-only records on 010."),
    "mirror": (
        "observational",
        "Count review targets against port names alone. No downstream improvement established.",
    ),
    "levels": ("specialised", "Compare replay actions with metadata alone."),
    "ego": (
        "specialised",
        "Compare paid reviews and recovered errors on 011 with never and always reviewing.",
    ),
    "synthesis": ("beneficial", "Infer x + 2 from three pairs. Test 9 against a table lookup."),
    "frankenbolt": (
        "specialised",
        "Compare verified reach and patrol artifacts with an uncompiled robot template. No device.",
    ),
    "drfrankenstein": (
        "specialised",
        "Check compiled output against the template. Shared construction path with Frankenbolt.",
    ),
    "needs": (
        "beneficial",
        "Two identical attempts in isolated SQLite against last observation only.",
    ),
    "introspection": (
        "specialised",
        "Compare candidate retrieval with literal search. This tests retrieval alone.",
    ),
    "hive": (
        "equivalent",
        "Replay the saved channel choice against constant pressure. One case cannot establish superior planning.",
    ),
}


def supports(key, runs):
    """Keep broken probes from earning a positive label just by changing an output."""
    present, cut = runs["present"], runs["disconnected"]
    if key == "freud":
        return (
            present["action"] == cut["action"] and present["records"] == 6 and cut["records"] == 0
        )
    if key == "ego":
        return present == [[0, []], [1, ["placed", "shared"]]]
    if key == "synthesis":
        return present == 11 and cut is None
    if key == "needs":
        return present == [1, 2]
    if key == "learn":
        return present == [["pandora/it.py"]] * 2 and cut == [[], []]
    if key == "language":
        return present and not cut
    if key == "introspection":
        return "pandora.it" in present
    if key == "catalog":
        return all(v["total"] > 0 for v in present.values())
    if key == "einstein":
        return all(present[q]["total"] == cut[q]["total"] for q in present) and any(
            present[q]["folders"] > cut[q]["folders"] for q in present
        )
    if key == "levels":
        return present["ports"] == 6 and len(present["actions"]) == 3
    if key == "frankenbolt":
        return len(set(present)) == 2
    return bool(present)


def audit(entries, key, body=False):
    if key == "creature":
        if not body:
            return {
                "verdict": "inconclusive",
                "test": "Use audit creature --body for the controlled physical replay.",
            }
        from .hive import verify

        folder = ROOT / "biped/results/pandora_growth_02"
        receipt = verify(folder)
        evidence = json.loads((folder / "evidence.json").read_bytes())
        return {
            "verdict": "specialised",
            "test": "Live physics replay of a saved choice. Swap and two cuts, three starts. Behaviour untested.",
            "receipt": receipt,
            "interventions": evidence["results"],
        }
    if key not in TESTS:
        return {
            "verdict": "inconclusive",
            "test": "No independent decision attributed in the bounded audit.",
        }
    label, task = TESTS[key]
    runs = {m: probe(entries, key, m) for m in MODES}
    restored = runs["present"] == runs["restored"]
    changed = runs["present"] != runs["disconnected"]
    equivalent = runs["present"] == runs["replacement"]
    if (
        not restored
        or not supports(key, runs)
        or (label == "equivalent" and not equivalent)
        or (label != "equivalent" and not changed)
    ):
        label = "inconclusive"
    return {
        "verdict": label,
        "test": task,
        "changed": changed,
        "same_as_replacement": equivalent,
        "restored": restored,
        "runs": runs,
    }


def run(entries, keys, body=False):
    results = {}
    for key in keys:
        try:
            results[key] = audit(entries, key, body)
        except (ValueError, TypeError, ImportError, RuntimeError, KeyError, OSError) as exc:
            results[key] = {"verdict": "inconclusive", "test": str(exc)}
    return results
