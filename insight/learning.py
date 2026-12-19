"""Bounded learning inside a cold Insight replay. Never import code from a snapshot."""
from collections import Counter, defaultdict
from hashlib import sha256
import json

from librarian import health
from mendel.research import validate
from . import ROOT, neighbours, pupils


def digest(raw):
    return sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def prepare(repo, snapshot, epoch):
    """Match both the public Git objects and the immutable local lesson inputs."""
    rev = snapshot["revision"]
    catalog = "docs/argiope/catalog.json"
    body = "argiope/research-body.json"
    source = health.blobs(repo, rev, [catalog, body])
    records = {r["genome"]["id"]: r for r in json.loads(source[catalog])["experiments"]}
    genes = {k: v["genome"] for k, v in records.items()}
    links = validate(genes, json.loads(source[body]))
    paths = sorted(set.union(*(pupils.evidence(port) for port in pupils.PORTS)))
    present = health.git(repo, "ls-tree", "-r", "--name-only", rev, "--", *paths).decode().splitlines()
    blobs = health.blobs(repo, rev, present)
    verified = {p: digest(data) for p, data in blobs.items()
                if digest(data) == digest((ROOT/p).read_bytes())}
    studies = {}
    for key, gene in genes.items():
        record = records[key]
        if record["comparisons"] != links[key]:
            raise ValueError("Stale public comparison")
        anchors = [p for p in paths if p in gene["sources"] and p in verified
                   and record["sha256"].get(p) == verified[p]]
        studies[key] = dict(words=neighbours.features(gene), anchors=anchors,
                            peers=sorted({m for g in links[key] for m in g["members"]} - {key}))
    return dict(epoch=epoch, studies=studies, pins=verified)


def contract(row, lesson, pins):
    if row["kind"] != "authored":
        return None, "instrument only"
    parts = row["bindings"] if row.get("status") == "verified" else row["parts"]
    if set(parts) != pupils.PARTS:
        return None, "no supported reader for these parts"
    matches = [p for p in pupils.PORTS if pupils.anchors(p) <= set(lesson["anchors"])
               and pupils.evidence(p) <= pins.keys()]
    if len(matches) != 1:
        return None, "missing or ambiguous evidence"
    return matches[0], None


def consolidate(result, data):
    rows = result["studies"]
    studies = data["studies"]
    pending = {key for key, row in rows.items() if row["status"] == "unmapped"}
    words = {k: r["words"] for k, r in studies.items()}
    labels = {k: set(r["peers"]) for k, r in studies.items()}
    retrieval, exams = neighbours.train(words, labels, pending)
    readers, groups = {}, defaultdict(list)
    reasons = Counter()
    # Promotion changes the backlog, but recall still needs independent cue evidence.
    goals = {"position": "position", "relation": "event"}
    verified = {k: goals[r["goal"]] for k, r in rows.items()
                if r["status"] == "verified" and r.get("goal") in goals}
    for k in sorted(pending | verified.keys()):
        row = rows[k]
        if k in pending:
            row["comparison"] = exams.get(k, {})
        port, reason = contract(row, studies[k], data["pins"])
        if k in verified and port != verified[k]:
            continue
        if port:
            if port not in readers:
                readers[port] = pupils.learn(port, data["epoch"])
            row["examiner"] = port
        else:
            reasons[reason] += 1
            row["gap"] = reason
            groups[(row["kind"], tuple(sorted(row["parts"])))].append(k)
    # Share a review queue, never a verdict. Preserve individual misses and disagreements.
    families = []
    for (kind, parts), keys in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        families.append(dict(kind=kind, parts=list(parts), studies=keys))
    result["learning"] = dict(readers=readers, families=families, pins=data["pins"])
    result["summary"]["learning"] = dict(
        epoch=data["epoch"], examined=len(pending), retrieval=retrieval,
        readers=sorted(readers), covered=sorted(k for k in pending if "examiner" in rows[k]),
        verified_with_examiner=sorted(k for k in verified if "examiner" in rows[k]),
        unresolved=sum(reasons.values()), reasons=dict(reasons), families=len(families))


def retain(previous, current):
    """Keep inactive rules for comparison. Missing evidence cannot activate a rule."""
    old = previous.get("learning", {})
    new = current.get("learning")
    if not new:
        if old:
            raise ValueError("Learning report missing")
        return
    archive = dict(old.get("retained", {}))
    archive.update({k:v["rules"] for k,v in old.get("readers", {}).items()})
    for port, reader in new["readers"].items():
        if port in archive and archive[port] != reader["rules"]:
            raise ValueError("Learned cue table changed")
        archive.pop(port, None)
    new["retained"] = archive
