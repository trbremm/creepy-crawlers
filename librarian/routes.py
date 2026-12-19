"""Print comparison routes for unmapped public studies. Never bind a skill."""
from collections import Counter, deque
import json
import sys

from insight import harvest
from . import health
from .relations import ROOT, connect, pulse


def routes(body, statuses):
    """Use one shortest path by question count. Break ties by stable ID."""
    groups = sorted(body["groups"], key=lambda g: g["id"])
    by_study = {key: [] for key in statuses}
    for group in groups:
        for key in group["members"]:
            by_study[key].append(group)
    queue = deque(sorted(k for k, s in statuses.items() if s == "verified"))
    if not queue:
        raise ValueError("No verified comparison endpoint")
    paths = {k: [] for k in queue}
    while queue:
        here = queue.popleft()
        for group in by_study[here]:
            for key in sorted(group["members"]):
                if key not in paths:
                    paths[key] = [(group["id"], here), *paths[here]]
                    queue.append(key)
    if paths.keys() != statuses.keys():
        raise ValueError("Missing comparison path")
    return {k: paths[k] for k in sorted(paths) if statuses[k] == "unmapped"}


def report(revision):
    rev = health.git(ROOT, "rev-parse", "--verify", "--end-of-options",
                     revision + "^{commit}").decode().strip()
    catalog = "docs/argiope/catalog.json"
    genome = "argiope/research-body.json"
    blobs = health.blobs(ROOT, rev, [catalog, genome])
    body = json.loads(blobs[genome])
    records = {row["genome"]["id"]: row for row in json.loads(blobs[catalog])["experiments"]}
    result = harvest.extract(harvest.inputs(ROOT, rev))
    statuses = {k: v["status"] for k, v in result["studies"].items() if v["status"] != "draft"}
    if statuses.keys() != records.keys():
        raise ValueError("Catalog mismatch")
    links = connect({k: r["genome"] for k, r in records.items()}, body)
    if any(links[k] != r["comparisons"] for k, r in records.items()):
        raise ValueError("Rebuild the comparison catalog")
    paths = routes(body, statuses)
    for endpoint in {p[-1][1] for p in paths.values()}:
        if pulse(body, endpoint) != set(records):
            raise ValueError("Incomplete reverse pulse")

    def link(k):
        return f"[{k}](https://trbremm.github.io/creepy-crawlers/{records[k]['lab']})"

    counts = Counter(statuses.values())
    print("# From an unmapped study to a verified reader\n")
    print(f"Snapshot `{rev}` covers {len(records)} studies. "
          f"{counts['verified']} have verified mappings, {counts['manual']} have manual mappings "
          f"and {len(paths)} are unmapped.\n")
    print("Follow a row from left to right. Each arrow names a comparison in the table below. "
          "The last study has its own verified reader. A short route gives a place to investigate. "
          "It supplies no evidence that the reader transfers. Each study opens its public lab.\n")
    print("## Routes by first comparison\n")
    print("Unmapped study | Questions and studies along one shortest route")
    print("---|---")
    used = set()
    for key, path in sorted(paths.items(), key=lambda item: (item[1][0][0], item[0])):
        used.update(name for name, _ in path)
        print(link(key), "|", " ".join(f"[{name}](#{name}) → {link(other)}" for name, other in path))
    print("\n## Questions and controls")
    for group in sorted(body["groups"], key=lambda g: g["id"]):
        if group["id"] in used:
            print("\n###", group["id"])
            print("\n" + group["question"] + " " + group["check"])


if __name__ == "__main__":
    report(sys.argv[1] if len(sys.argv) > 1 else "HEAD")
