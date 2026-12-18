"""Read the last fetched public snapshot as data. Never load code from its tree."""
from collections import Counter, defaultdict
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import os
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit

from debt._common import NOTE
from oppenheimer.flags import summarize


def git(repo, *args, data=None):
    cmd = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args]
    return subprocess.run(cmd, input=data, capture_output=True, check=True, timeout=100, cwd=repo,
                          env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")).stdout


def blobs(repo, revision, paths):
    paths = sorted(set(paths))
    if any("\n" in p or "\r" in p for p in paths):
        raise ValueError("Invalid snapshot path")
    data = "".join(f"{revision}:{p}\n" for p in paths).encode()
    stream = io.BytesIO(git(repo, "cat-file", "--batch", data=data))
    out = {}
    for p in paths:
        head = stream.readline().split()
        if len(head) != 3 or head[1] != b"blob":
            raise ValueError(f"Missing public blob {p}")
        out[p] = stream.read(int(head[2]))
        if stream.read(1) != b"\n":
            raise ValueError("Short read")
    return out


def trees(repo, now):
    records = git(repo, "worktree", "list", "--porcelain", "-z").decode().split("\0\0")
    paths, heads, missing, locked = [], {}, 0, 0
    suspect = []
    common = (repo/".git").resolve()
    for raw in records:
        if not raw:
            continue
        row = dict(field.partition(" ")[::2] for field in raw.split("\0"))
        path = Path(row["worktree"])
        if not path.is_dir() or not (path/".git").exists():
            missing += 1
        elif "locked" in row:
            locked += 1
        else:
            # Exclude moved or replaced checkouts and pending writes.
            meta = path/".git"
            if meta.is_file():
                pointer = meta.read_text(encoding="utf8").strip()
                meta = (path/pointer.removeprefix("gitdir: ")).resolve()
                if meta.parent != common/"worktrees" or not meta.is_dir():
                    missing += 1
                    continue
            elif meta.resolve() != common:
                missing += 1
                continue
            writing = meta/"index.lock"
            if writing.exists():
                locked += 1
                if now-writing.stat().st_mtime>7200:
                    suspect.append(str(path))
                continue
            paths.append(path)
            if "HEAD" in row:
                heads[str(path)] = row["HEAD"]
    stamps = git(repo, "log", "--no-walk", "--format=%H %ct", *set(heads.values()), "--") if heads else b""
    dates = dict(line.split() for line in stamps.decode().splitlines())
    older = [p for p,key in heads.items() if key in dates and now-int(dates[key])>604800]
    return paths, dict(available=len(paths), missing=missing, locked=locked,
                       old_tips_for_review=older, long_index_locks=suspect)


def library(genes, body):
    """Preserve duplicate and bridge evidence. Suggestions never write links."""
    from .relations import pulse
    groups = body["groups"]
    pairs = Counter()
    cuts = {}
    for g in groups:
        for i,k in enumerate(g["members"]):
            pairs.update(tuple(sorted((k,j))) for j in g["members"][i+1:])
        count = len(genes)-len(pulse(body, "research-body", g["id"]))
        if count:
            cuts[g["id"]] = count
    shared = defaultdict(list)
    for k,g in genes.items():
        for part in set(g["parts"]):
            shared[part].append(k)
    proposals = []
    for part, ids in sorted(shared.items(), key=lambda item:(len(item[1]), item[0])):
        for i,k in enumerate(ids):
            for other in ids[i+1:]:
                if not pairs[tuple(sorted((k,other)))]:
                    proposals.append([part,k,other])
                    break
            if len(proposals)>=12:
                break
        if len(proposals)>=12:
            break
    return dict(studies=len(genes), questions=len(groups), disconnected=sorted(genes.keys()-pulse(body,"research-body")),
                cuts=cuts, repeated_pairs=[list(pair) for pair,n in pairs.items() if n>1],
                comparisons_to_review=proposals)


def handoffs(repo, rev):
    paths = git(repo, "ls-tree", "-r", "--name-only", rev, "--", "oppenheimer/memory").decode().splitlines()
    cards = [json.loads(data) for data in blobs(repo, rev, [p for p in paths if p.endswith(".json")]).values()]
    queries = []
    for c in cards:
        if not (re.fullmatch("[0-9a-f]{40}", c["revision"]) and
                re.fullmatch(r"log/\d{4}-\d\d-\d\d/[\w.-]+\.md", c["source"])):
            raise ValueError("Invalid public handoff")
        queries.extend([f"{r}:{c['source']}\n" for r in (c["revision"],rev)])
    hashes = git(repo, "cat-file", "--batch-check", data="".join(queries).encode()).decode().splitlines()
    groups = defaultdict(list)
    for c, old, current in zip(cards, hashes[::2], hashes[1::2], strict=True):
        if " blob " not in old:
            raise ValueError("Missing historical evidence")
        groups[c["topic"]].append(dict(outcome=c["outcome"], evidence=old.split()[0], stale=old!=current))
    from pandora.historian import attach
    report = dict(cards=len(cards), topics=len(groups),
                review={r["topic"]:r["flags"] for r in summarize(groups) if r["flags"]})
    return attach(report, repo, rev)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        self.links.extend(v for k,v in attrs if k in ("href","src") and v)


def site(repo, rev, catalog):
    names = set(git(repo,"ls-tree","-r","--name-only",rev,"--","docs").decode().splitlines())
    pages = json.loads(blobs(repo,rev,["docs/pages.json"])["docs/pages.json"])["pages"]
    expected = {"docs/"+(p["path"] or "") for p in pages}
    expected = {p+"index.html" if p.endswith("/") else p for p in expected}
    missing = expected-names
    for row in catalog["experiments"]:
        missing.update("docs/"+row[k] for k in ("play","lab") if "docs/"+row[k] not in expected)
    broken = []
    for p,raw in blobs(repo,rev,expected & names).items():
        parser = Links()
        parser.feed(raw.decode())
        for link in parser.links:
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
                continue
            dst = posixpath.normpath(posixpath.join(posixpath.dirname(p), unquote(url.path)))
            if dst not in names and dst+"/index.html" not in names:
                broken.append([p,dst])
    deps = {p:d for row in catalog["experiments"] for p,d in row["sha256"].items()}
    stale = [p for p,raw in blobs(repo,rev,deps).items()
             if hashlib.sha256(raw.replace(b"\r\n",b"\n")).hexdigest()!=deps[p]]
    return dict(pages=len(expected), missing=sorted(missing), broken=broken[:30], stale=stale)


def weekly(repo, rev, failures):
    paths = git(repo, "ls-tree","-r","--name-only",rev,"--","debt").decode().splitlines()
    items = [p for p in paths if re.match(r"debt/(research|pool|tech)/\d.*\.md$",p)]
    counts = Counter()
    attention = []
    for path,raw in blobs(repo,rev,items).items():
        notes = NOTE.findall(raw.decode("utf8"))
        if notes:
            counts[path.split("/")[1]+"/"+notes[-1][-1]] += 1
            if notes[-1][-1] in ("ask","open","reopen","release"):
                attention.append(path)
    return dict(debt=dict(counts), for_review=sorted(attention), repeated_failures={k:v for k,v in failures.items() if v>=2})
