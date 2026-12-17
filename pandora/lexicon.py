"""Local language shelf. Meanings are data, never executable instructions."""
import argparse
import json
import re
import sqlite3
import unicodedata
from contextlib import closing

from . import needs


def key(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split()).strip(".!?")


class Shelf:
    def __init__(self, path=None):
        self.path = path or needs.location().with_name("language.sqlite3")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS meanings (
                id INTEGER PRIMARY KEY AUTOINCREMENT, scope TEXT, phrase TEXT,
                meaning TEXT, source TEXT, evidence TEXT, approved INTEGER,
                created TEXT DEFAULT CURRENT_TIMESTAMP)""")

    def record(self, scope, phrase, meaning, source, evidence="", *, approved=False):
        for v in (scope, phrase, meaning, source, evidence):
            if not isinstance(v, str) or len(v)>1200 or "\0" in v:
                raise ValueError("Invalid vocabulary entry")
        if not all(key(v) for v in (scope, phrase, meaning, source)):
            raise ValueError("Missing vocabulary field")
        with closing(sqlite3.connect(self.path)) as db, db:
            return db.execute("""INSERT INTO meanings
                (scope,phrase,meaning,source,evidence,approved) VALUES(?,?,?,?,?,?)""",
                (key(scope),key(phrase),meaning,source,evidence,int(approved))).lastrowid

    def forget(self, scope, number):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM meanings WHERE scope=? AND id=?", (key(scope),number))

    def entries(self, scope):
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute(
                "SELECT * FROM meanings WHERE scope=? ORDER BY id DESC",(key(scope),))]

    def review(self, scope, text):
        """One normalized span owns both recognition and modifier placement."""
        normalized = key(text)
        candidates = []
        for row in self.entries(scope):
            if not row["approved"]:
                continue
            found = re.search(r"(?<!\w)"+re.escape(row["phrase"])+r"(?!\w)", normalized)
            if found:
                candidates.append(dict(**row, prefix=normalized[:found.start()].strip(),
                                       suffix=normalized[found.end():].strip()))
        return dict(candidates=candidates, defaults=[], evidence=[r["id"] for r in candidates],
                    question="Which meaning should I use?" if len(candidates)>1 else None)

    def match(self, scope, text):
        return self.review(scope,text)["candidates"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scope")
    cli.add_argument("text")
    cli.add_argument("--propose")
    cli.add_argument("--source")
    args = cli.parse_args()
    shelf = Shelf()
    if args.propose:
        if not args.source:
            cli.error("Supply --source with --propose")
        print(shelf.record(args.scope,args.text,args.propose,args.source))
    else:
        print(json.dumps(shelf.match(args.scope,args.text),indent=2))
