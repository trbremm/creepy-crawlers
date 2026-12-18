"""Require a public history decision before starting a research effort."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from librarian.health import git
from mendel.experiment import require, unique
from mendel.research import explanation
from .historian import LINKS, MILESTONES, SOURCES

FOLDER = "librarian/reviews/"
HELP = 'Run python -m pandora history prepare "Public effort title" --out FILE, fill each decision, why and test, then pass --history FILE.'
STOP = set("the a of in for and on with to how can do from this that test study research review".split())


def words(text):
    return set(re.findall(r"[a-z0-9]{3,}", text.casefold())) - STOP


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def baseline(repo, ref):
    rev = git(repo, "rev-parse", "--verify", "--end-of-options", ref+"^{commit}").decode().strip()
    catalog = json.loads(git(repo, "show", rev+":docs/argiope/catalog.json"))
    return rev, [row["genome"] for row in catalog["experiments"]
                 if not words(row["genome"]["id"]) & {"thiago", "private", "blind", "observer", "personal", "prompts", "prompt"}]


def leads(repo, base, title):
    rev, studies = base
    terms = words(title)
    require(bool(terms), "Use a descriptive public effort title")
    require(not terms & {"thiago", "private", "personal", "blind", "prompts", "prompt"},
            "Use a neutral public title outside private or blind work")
    if terms & {"historian", "homeostasis"}:
        path = "log/2026-12-14/1340-historian-checks-a-librarian-lead-across.md"
        pin = "08f055749eb1c45878853b5b75fb52d0768a7469"
        require(git(repo, "rev-parse", rev+":"+path).decode().strip() == pin,
                "Historical reader evidence changed. Review the pin.")
        yield dict(source=path, pin=pin, reason="historical reader",
                   finding="The same path was absent at HEAD and present at the receipt revision.",
                   control="Distinguish a missing revision from a missing file and check changed content.")
    if terms & {"highlife", "lwss", "glider", "life", "soup", "swaps"}:
        for link in LINKS:
            pair = [link["earlier"], link["later"]]
            paths = [SOURCES[key][0] for key in pair]
            for key, path in zip(pair, paths):
                require(git(repo, "rev-parse", rev+":"+path).decode().strip() == SOURCES[key][1],
                        "Milestone changed. Recheck " + path)
            yield dict(source=" -> ".join(paths), pin=digest([SOURCES[k] for k in pair]),
                       reason=link["relation"], finding=" ".join(MILESTONES[k] for k in pair),
                       uncertainty=link["uncertain"], control=link["repeat"])
    # The catalog supplies an additional candidate, never a verdict.
    def overlap(g):
        return terms & words(" ".join([g["id"], g["title"], g["question"], *g["parts"]]))
    require(bool(studies), "No public catalog available")
    best = min(studies, key=lambda g: (-len(overlap(g)), g["id"] != "site-librarian", g["id"]))
    match = sorted(overlap(best))
    yield dict(source=best["id"], pin=digest(best),
               reason="candidate: " + ", ".join(match) if match else "no overlap: contrast only",
               question=best["question"], finding=best.get("observe", best["question"]),
               status=best.get("status", "candidate"), sources=best.get("sources", []),
               control=best["control"], uncertainty=best["limits"])


def prepare(repo, base, title):
    return dict(title=title, responses=[dict(lead=x, decision="", why="", test="")
                                       for x in leads(repo, base, title)])


def validate(review, title, expected):
    require(isinstance(review, dict) and set(review) == {"title", "responses"}
            and review["title"] == title, "History belongs to another effort")
    rows = review["responses"]
    require(isinstance(rows, list) and len(rows) == len(expected["responses"]),
            "Respond to every history result")
    seen = set()
    for row, original in zip(rows, expected["responses"]):
        require(isinstance(row, dict) and set(row) == set(original) and row["lead"] == original["lead"],
                "Stale or edited history. Prepare again.")
        lead = original["lead"]
        require(row["decision"] in ("reuse", "challenge", "contrast"),
                "Choose reuse, challenge or contrast for " + lead["source"])
        if lead["reason"].startswith("no overlap"):
            require(row["decision"] == "contrast", "No overlap. Explain the mismatch.")
        explanation(row["why"], row["test"])
        cues = words(lead["control"]) - words("same other check compare repeat control before after")
        require(not cues or cues & words(row["why"]+" "+row["test"]),
                "Discuss a specific control term from " + lead["source"])
        for field in ("why", "test"):
            value = " ".join(row[field].casefold().split())
            require(value not in seen and value != lead["control"].casefold().strip(),
                    "Write a distinct reason and deciding test for each result")
            seen.add(value)
    return review


def read_review(repo, title, filename):
    require(bool(filename) and "\n" not in title and "\r" not in title, HELP)
    require(os.environ.get("PANDORA_HISTORIAN") != "0", "Historian disabled. Research start paused.")
    data = json.loads(Path(filename).read_bytes(), object_pairs_hook=unique)
    validate(data, title, prepare(repo, baseline(repo, "HEAD"), title))
    blob = git(repo, "hash-object", "--stdin", data=encode(data).encode()).strip()
    require(blob not in previous(repo, "HEAD"), "Write a fresh history response for this effort")
    return data


def previous(repo, rev):
    return {line.split()[2] for line in git(repo, "ls-tree", "-r", rev, "--", FOLDER).splitlines()}


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def receipt(path):
    return FOLDER + path[4:-3].replace("/", "-") + ".json"


def save(root, path, review):
    dest = Path(root) / receipt(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf8", newline="\n") as out:
        out.write(encode(review))


def check(repo, ref):
    base = baseline(repo, ref)
    rev = base[0]
    def changed(*flags):
        return set(git(repo, "diff", "--cached", "--no-renames", "--name-only", "-z",
                       *flags, rev, "--", "log", FOLDER, "experiments").decode().split("\0")) - {""}
    added = changed("--diff-filter=A")
    logs = sorted(p for p in added if re.fullmatch(r"log/\d{4}-\d\d-\d\d/[^/]+\.md", p))
    for path in sorted(added):
        if re.fullmatch(r"experiments/[^/]+\.json", path):
            study = json.loads(git(repo, "show", ":"+path), object_pairs_hook=unique)
            require(isinstance(study, dict) and isinstance(study.get("sources"), list)
                    and any(source in logs for source in study["sources"]),
                    "A new experiment needs a reviewed log in this change: " + path)
    reviews = {p for p in changed() if p.startswith(FOLDER)}
    require(reviews == {receipt(p) for p in logs} and reviews <= added,
            "Each new entry needs its own immutable history review. " + HELP)
    old = previous(repo, rev)
    seen = set()
    for path in logs:
        require(git(repo, "rev-parse", ":"+receipt(path)).strip() not in old,
                "Reused a previous history file. Review this effort separately.")
        heading = git(repo, "show", ":"+path).decode("utf8").partition("\n")[0]
        title = heading.partition(" — ")[2].strip()
        require(bool(title), "Use log/new.py for a public title in " + path)
        data = json.loads(git(repo, "show", ":"+receipt(path)), object_pairs_hook=unique)
        require(git(repo, "show", ":"+receipt(path)) == encode(data).encode(),
                "Use the review file written by log/new.py")
        validate(data, title, prepare(repo, base, title))
        key = digest(data["responses"])
        require(key not in seen, "Repeated history response across efforts")
        seen.add(key)
    return len(logs)


def main(argv):
    parser = argparse.ArgumentParser(prog="python -m pandora history")
    sub = parser.add_subparsers(dest="action", required=True)
    start = sub.add_parser("prepare")
    start.add_argument("title")
    start.add_argument("--out", type=Path, required=True)
    sub.add_parser("check").add_argument("--base", required=True)
    args = parser.parse_args(argv)
    repo = Path.cwd()
    try:
        if args.action == "check":
            print("Historian checked", check(repo, args.base), "new entries")
        else:
            require(os.environ.get("PANDORA_HISTORIAN") != "0", "Historian disabled")
            review = prepare(repo, baseline(repo, "HEAD"), args.title.strip())
            with args.out.open("x", encoding="utf8") as out:
                json.dump(review, out, ensure_ascii=False, indent=2)
            print(json.dumps(review, indent=2))
            print("Fill decision (reuse, challenge or contrast), why and test. Pass --history", args.out)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0
