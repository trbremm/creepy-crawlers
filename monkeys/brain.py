"""Fit a nearest-example model on local Pandora entries. Never import lessons."""
import ast
from difflib import SequenceMatcher
from collections import Counter
import math
import json
from pathlib import Path
import re
import sqlite3

from pandora.catalog import Entry, catalog, search
from pandora.steampunk import SearchIndex
from pandora import learn, synthesis

SEPARATOR = re.compile(r"\s*(?:[,;+]|\b(?:and|with|plus)\b)\s*", re.I)

START = '''from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout

app = QApplication([])
window = QWidget()
window.setWindowTitle("My studio")
window.resize(430, 480)
window.setStyleSheet("""
    QWidget { background: #18212b; color: #eef4ed; font-size: 16px; }
    QPushButton { background: #a4e8bd; color: #14281e; padding: 9px; border-radius: 6px; }
    QPushButton:hover { background: #cbf8dc; }
    QLineEdit, QPlainTextEdit, QListWidget, QSpinBox { background: #263440; padding: 8px; }
""")
layout = QVBoxLayout(window)
layout.setSpacing(12)

'''
END = '''# Monkeys • show
window.show()
app.exec()
'''


def terms(text):
    return set(re.findall(r"\w+", text.casefold())) - set(
        "a an the make create build please me my for with and add app i want to".split())


class Brain:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS lessons (phrase TEXT PRIMARY KEY, code TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS edits (phrase TEXT PRIMARY KEY, original TEXT, replacement TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS operations (name TEXT PRIMARY KEY, dtype TEXT, tree TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS aliases (phrase TEXT PRIMARY KEY, target TEXT)")
        self.seeds = catalog(Path(__file__).parent / "seeds")
        self.fit()

    def operations(self):
        stored = self.db.execute("SELECT name, dtype, tree FROM operations ORDER BY rowid DESC LIMIT 12")
        return [(name, dtype, json.loads(tree)) for name, dtype, tree in stored]

    def grow(self, signature, examples, reuse=True, **limits):
        memory = self.operations() if reuse else ()
        return synthesis.solve(signature, examples, memory, **limits)

    def remember(self, signature, examples, solution):
        name, args, rows = synthesis.parse(signature, examples)
        if len(args) != 1 or not isinstance(solution.tree, list):
            raise ValueError("Remember a composed, single-argument function.")
        data = json.dumps(solution.tree)
        if len(data) > 2048:
            raise ValueError("This operation is too large to reuse.")
        dtype = synthesis.column([xs[0] for xs, _ in rows])
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO operations VALUES (?, ?, ?)", (name, dtype, data))

    def fit(self):
        self.examples = {}
        self.source = {}
        self.edits = {}
        for item in search(self.seeds, kind="script"):
            code = (self.seeds.root / item.path).read_text(encoding="utf8")
            doc = ast.get_docstring(ast.parse(code).body[0])
            self.source[item.name] = code
            for phrase in doc.split("|"):
                self.examples[phrase.strip()] = item.name
        for phrase, code in self.db.execute("SELECT phrase, code FROM lessons"):
            key = "taught / " + phrase
            self.source[key] = code
            self.examples[phrase] = key
        for phrase, old, new in self.db.execute("SELECT phrase, original, replacement FROM edits"):
            key = "edit / " + phrase
            self.edits[key] = (old, new)
            self.examples[phrase] = key
        self.features = {p: terms(p) for p in self.examples}
        counts = Counter(w for words in self.features.values() for w in words)
        self.weights = {w: 1 + math.log(len(self.examples) / n) for w, n in counts.items()}
        self.index = SearchIndex({p: Entry(p, "lesson", key) for p, key in self.examples.items()})
        self.exact = {Path(k).stem: k for k in self.source if k in self.seeds}
        self.exact.update((learn.normalize(p), k) for p, k in self.examples.items())
        self.aliases = dict(self.db.execute("SELECT phrase, target FROM aliases ORDER BY phrase"))

    def teach_phrase(self, phrase, target):
        phrase = learn.normalize(phrase)
        if not terms(phrase) or SEPARATOR.search(phrase):
            raise ValueError("Teach one phrase without and, with, plus, commas, + or semicolons.")
        if phrase in self.exact:
            raise ValueError("That name already belongs to a starter or lesson.")
        if target not in self.source and target not in self.edits:
            raise ValueError("Choose an existing starter or lesson.")
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO aliases VALUES (?, ?)", (phrase, target))
        self.fit()

    def forget_phrase(self, phrase):
        with self.db:
            self.db.execute("DELETE FROM aliases WHERE phrase=?", (learn.normalize(phrase),))
        self.fit()

    def reviewed_match(self, phrase):
        key = learn.normalize(phrase)
        if key in self.exact:
            return self.exact[key], ()
        if key in self.aliases:
            return self.aliases[key], ()
        result = learn.suggest(self.aliases, key)
        if result:
            return result
        raise ValueError(f"No reviewed match for “{phrase}”. Use Teach phrase or try a starter.")

    def teach(self, phrase, code, before=None):
        if not terms(phrase) or not code.strip():
            raise ValueError("Give your code a distinctive phrase.")
        compile(code, "<lesson>", "exec")
        phrase = phrase.strip().casefold()
        with self.db:
            self.db.execute("DELETE FROM aliases WHERE phrase=?", (learn.normalize(phrase),))
            # A script becoming an edit (or vice versa) invalidates its old links.
            obsolete = ("edit / " if before is None else "taught / ") + phrase
            self.db.execute("DELETE FROM aliases WHERE target=?", (obsolete,))
            self.db.execute("DELETE FROM lessons WHERE phrase=?", (phrase,))
            self.db.execute("DELETE FROM edits WHERE phrase=?", (phrase,))
            if before is None:
                self.db.execute("INSERT INTO lessons VALUES (?, ?)", (phrase, code))
            else:
                a, b = before.splitlines(True), code.splitlines(True)
                changes = [op for op in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
                           if op[0] != "equal"]
                if len(changes) != 1:
                    raise ValueError("Change one continuous block since Draft, Add or Open to teach an edit.")
                _, i, j, k, m = changes[0]
                if i == j:  # Attach an insertion to its preceding or following line.
                    if i:
                        i, k = i - 1, k - 1
                    else:
                        j, m = j + 1, m + 1
                old, new = "".join(a[i:j]), "".join(b[k:m])
                if not old.strip() or before.count(old) != 1:
                    raise ValueError("Change a unique block so Monkeys can find it again.")
                self.db.execute("INSERT INTO edits VALUES (?, ?, ?)", (phrase, old, new))
        self.fit()

    def match(self, phrase):
        query = terms(phrase)
        candidates = {e.name for word in sorted(query) for e in self.index.matches([word], "lesson")
                      if word in self.features[e.name]}
        if not candidates:
            raise ValueError(f"No local example for “{phrase}”. Try a starter or teach this phrase.")

        def mass(words):
            return sum(self.weights.get(w, 1) for w in sorted(words))

        def rank(p):
            x = self.features[p]
            score = mass(query & x) / math.sqrt(mass(query) * mass(x))
            return (p == phrase.strip().casefold(), score, self.examples[p] not in self.seeds, p)

        return self.examples[max(candidates, key=rank)]

    def draft(self, prompt, current="", *, reviewed=False):
        code, keys, _ = self.plan(prompt, current, reviewed=reviewed)
        return code, keys

    def plan(self, prompt, current="", *, reviewed=False):
        exact = self.examples.get(prompt.strip().casefold(), "")
        evidence = []
        if exact and exact not in self.seeds:
            keys = [exact]
        else:
            keys = []
            for piece in SEPARATOR.split(prompt):
                if not piece.strip():
                    continue
                if reviewed:
                    target, support = self.reviewed_match(piece.strip())
                    if support:
                        evidence.append((target, support))
                    keys.append(target)
                else:
                    keys.append(self.match(piece.strip()))
        if not keys:
            raise ValueError("Describe an app first.")
        if any(k.startswith("taught / ") for k in keys):
            if current or len(keys) > 1:
                raise ValueError("Recall a taught script alone with Draft. Then add starter widgets.")
            return self.source[keys[0]], keys, evidence
        code = current or START + END
        if not current and all(key in self.edits for key in keys):
            raise ValueError("Use + Add to apply an edit to the current script.")
        for key in keys:
            if key in self.edits:
                old, new = self.edits[key]
                matches = list(re.finditer("^" + re.escape(old) + ("" if old.endswith("\n") else r"\Z"),
                                           code, re.MULTILINE))
                if len(matches) != 1:
                    raise ValueError(f"{key} needs one matching block. Found {len(matches)}.")
                match = matches[0]
                code = code[:match.start()] + new + code[match.end():]
                continue
            if code.count(END) != 1:
                raise ValueError("Add needs the original Monkeys show block. Use Draft for a fresh script.")
            name = Path(key).stem
            i = 1
            while f"def {name}_{i}(" in code:
                i += 1
            fn = f"{name}_{i}"
            block = self.source[key].replace("def build(", f"def {fn}(", 1)
            code = code.replace(END, f"{block}\n{fn}(layout)\n\n{END}")
        compile(code, "<draft>", "exec")
        return code, keys, evidence
