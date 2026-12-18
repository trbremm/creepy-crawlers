"""Private, opt-in ledger. No imports from Pandora or the research suite."""
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3

from . import ACTIONS, Companion
from .retention import Adaptive


def local_path():
    root = Path.home()
    if os.name == "nt":
        root = root / "AppData" / "Local"
    else:
        root = root / ".local" / "state"
    return root / "ThiagoPilot" / "choices.sqlite3"


def guard(path):
    if (not path.is_absolute() or path.is_symlink() or path.parent.is_symlink()
            or str(path).startswith(("//", "\\\\"))):
        raise ValueError("Use an absolute local path without links")
    resolved = path.resolve()
    repo = Path(__file__).resolve().parents[1]
    if resolved.is_relative_to(repo) or any((d/".git").exists() for d in resolved.parents):
        raise ValueError("Refusing storage in a checkout")
    if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError("Refusing shared or invalid storage")


def check_id(value, prefix):
    if not re.fullmatch(prefix + r"[0-9]{1,9}", value):
        raise ValueError("Use a numeric ID with the documented prefix")


def request(path, cmd, *args):
    """One local transaction per explicit request. No implicit consent."""
    guard(path)
    if cmd not in {"forecast", "adaptive", "choose", "correct", "forget", "enable",
                   "disable", "inspect", "erase"}:
        raise ValueError("Unknown command")
    if cmd == "erase" and args != ("ALL",):
        raise ValueError("Confirm with erase ALL")
    if cmd in {"enable", "disable", "inspect"} and args:
        raise ValueError("Unexpected arguments")
    if not path.exists():
        if cmd in {"inspect", "disable", "erase"}:
            return dict(enabled=False, events=[])
        if cmd != "enable":
            raise ValueError("Disabled")
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(path, timeout=3)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA secure_delete=ON")
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS consent (id INTEGER PRIMARY KEY CHECK(id=1))")
        db.execute("""CREATE TABLE IF NOT EXISTS offers (
            id TEXT PRIMARY KEY, context TEXT NOT NULL, menu TEXT NOT NULL,
            forecast TEXT, choice TEXT, revealed INTEGER)""")
        enabled = bool(db.execute("SELECT 1 FROM consent").fetchone())
        if cmd == "enable":
            db.execute("INSERT OR IGNORE INTO consent VALUES(1)")
            return dict(enabled=True)
        if cmd in {"disable", "erase"}:
            db.execute("DELETE FROM consent")
            db.execute("DELETE FROM offers WHERE choice IS NULL")
            if cmd == "erase":
                db.execute("DELETE FROM offers")
            return dict(enabled=False)
        if cmd == "inspect":
            events = []
            for row in db.execute("SELECT * FROM offers ORDER BY rowid"):
                item = dict(row)
                item["menu"] = json.loads(item["menu"])
                if item["forecast"]:
                    item["forecast"] = json.loads(item["forecast"])
                events.append(item)
            return dict(enabled=enabled, events=events)
        if cmd != "forget" and not enabled:
            raise ValueError("Disabled")
        if not args:
            raise ValueError("Missing observation ID")
        key = args[0]
        check_id(key, "n")
        row = db.execute("SELECT * FROM offers WHERE id=?", (key,)).fetchone()
        if cmd in {"forecast", "adaptive"}:
            if row or len(args) < 2:
                raise ValueError("Duplicate ID or missing context")
            context = args[1]
            check_id(context, "c")
            options = args[2:] or ACTIONS
            model = Adaptive() if cmd == "adaptive" else Companion()
            for item in db.execute("""SELECT context, choice, menu FROM offers
                    WHERE choice IS NOT NULL AND context=? ORDER BY revealed""", (context,)):
                if cmd == "adaptive":
                    model.observe(context, item["choice"], json.loads(item["menu"]))
                else:
                    model.observe(context, item["choice"])
            prediction = dict(model.explain(context, options), reader=cmd)
            db.execute("INSERT INTO offers VALUES(?,?,?,?,NULL,NULL)",
                       (key, context, json.dumps(options), json.dumps(prediction)))
            return dict(id=key, **prediction)
        if not row:
            raise ValueError("Unknown observation")
        if cmd == "forget" and len(args) == 1:
            db.execute("DELETE FROM offers WHERE id=?", (key,))
        elif cmd in {"choose", "correct"} and len(args) == 2:
            if args[1] not in json.loads(row["menu"]):
                raise ValueError("Action was not offered")
            if (cmd == "choose") != (row["choice"] is None):
                raise ValueError("Choose once after forecast. Correct only a revealed choice.")
            db.execute("""UPDATE offers SET choice=?, revealed=COALESCE(revealed,
                (SELECT COALESCE(MAX(revealed),0)+1 FROM offers)) WHERE id=?""", (args[1], key))
        else:
            raise ValueError("Wrong number of arguments")
        if cmd in {"correct", "forget"} and row["choice"] is not None:
            # Even a stored support count can reveal a deleted choice.
            db.execute("DELETE FROM offers WHERE context=? AND choice IS NULL", (row["context"],))
            db.execute("UPDATE offers SET forecast=NULL WHERE context=?", (row["context"],))
        return dict(updated=True)
