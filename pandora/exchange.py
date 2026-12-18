"""Local, advisory reuse of public Argiope receipts. Never run retrieved text."""
import hashlib
import json
import re
import sqlite3
import sys

from . import growth
from .catalog import ROOT

OUTCOMES = ("local", "assisted", "failed", "inconclusive")
FIELDS = ("id", "title", "question", "mechanism", "observe", "control", "limits",
          "status", "source_revision")


def words(text):
    return set(re.findall(r"\w{4,}", text.casefold())) - set(
        "what when where does with from that this have into after could should "
        "would about through without using before than their they which".split())


def cards(root):
    path = root / "docs/argiope/catalog.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf8"))
    results = {}
    for item in data["experiments"]:
        g = item["genome"]
        if g.get("phase") != "ship":
            continue
        card = {k: g[k] for k in FIELDS}
        if not all(isinstance(v, str) and v.strip() for v in card.values()):
            raise ValueError("Invalid public research record")
        card["source"] = g["sources"][0]
        card["sha256"] = item["sha256"][card["source"]]
        key = growth.address(json.dumps([g, item["sha256"]], sort_keys=True))
        results[key] = card
    return results


def sync(root=None):
    """Call only after a successful public build or on explicit indexing."""
    if not growth.enabled():
        return 0
    rows = cards(root or ROOT)
    with growth.store() as db:
        db.executemany("INSERT OR IGNORE INTO research VALUES (?,?)",
                       [(k, json.dumps(c)) for k, c in rows.items()])
    return len(rows)


def after_build(status):
    if status != 0:
        return
    try:
        sync()
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, IndexError):
        print("Pandora could not index the public research catalog.", file=sys.stderr)


def inventory(db):
    records = {row["key"]: json.loads(row["card"])
               for row in db.execute("SELECT key,card FROM research")}
    try:
        here = cards(ROOT)
    except (OSError, ValueError, TypeError, KeyError, IndexError):
        print("Ignoring malformed local research catalog.", file=sys.stderr)
        here = {}
    records.update(here)
    return records, here


def review(key, outcome, task):
    if not growth.enabled() or outcome not in OUTCOMES:
        raise ValueError("Practice disabled or unknown outcome")
    cues = sorted(growth.address(w) for w in words(task))
    if not 2 <= len(cues) <= 24:
        raise ValueError("Give 2 to 24 distinct descriptive words of four or more letters")
    with growth.store() as db:
        records, _ = inventory(db)
        if key not in records:
            raise ValueError("Unknown evidence key")
        db.execute("INSERT OR IGNORE INTO research VALUES (?,?)", (key, json.dumps(records[key])))
        db.execute("INSERT OR IGNORE INTO transfers VALUES (?,?,?)", (key, outcome, json.dumps(cues)))


def location(card, root):
    if not re.fullmatch(r"log/\d{4}-\d\d-\d\d/[\w.-]+\.md", card["source"]):
        return "unchecked"
    source = (root / card["source"]).resolve()
    if not source.is_relative_to(root.resolve()) or not source.is_file():
        return "missing"
    digest = hashlib.sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return "matches" if digest == card["sha256"] else "changed"


def recall(question):
    if not growth.enabled():
        return []
    query = words(question)
    hashed = {growth.address(w) for w in query}
    with growth.store() as db:
        records, here = inventory(db)
        history = {}
        for key, outcome, cues in db.execute("SELECT key,outcome,cues FROM transfers"):
            if len(hashed.intersection(json.loads(cues))) >= 2:
                history.setdefault(key, set()).add(outcome)
    hits = []
    for key, card in records.items():
        matched = sorted(query & words(" ".join(card[k] for k in
                                                ("title", "question", "mechanism", "id"))))
        outcomes = sorted(history.get(key, ()))
        if not outcomes and (not matched or (len(matched) < 2 and len(query) > 1)):
            continue
        try:
            source = location(card, ROOT)
        except (OSError, ValueError, RuntimeError):
            source = "unreadable"
        if key not in here or source != "matches":
            check = "Historical evidence. Locate the exact revision before reuse."
        elif "failed" in outcomes or "inconclusive" in outcomes:
            check = "Challenge the transfer. Reproduce the failure before reuse."
        elif "assisted" in outcomes:
            check = "Repeat with assistance removed."
        else:
            check = "Replay locally against the original control."
        # A reviewed cue can be mentioned only to exclude it. Preserve the lead
        # but tell consumers when public wording alone would have abstained.
        transfer_only = bool(outcomes) and len(matched) < 2
        if transfer_only:
            check = "Only the reviewed cue qualifies. Check the requested measurement. " + check
        hits.append(dict(card, key=key, matched=matched, outcomes=outcomes, transfer_only=transfer_only,
                         in_checkout=key in here, first_source=source, next_check=check))
    hits.sort(key=lambda r: (not r["outcomes"], -len(r["matched"]), not r["in_checkout"], r["key"]))
    return hits[:4]
