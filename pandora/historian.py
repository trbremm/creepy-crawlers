"""Offline research history. Editorial comparisons, never behavioral inputs."""
import os
import re
import subprocess

from librarian import health

BASE = "8ef0b11d8f77ea6e831f5feac4f0f723036df213"
# Paths, immutable Git blob IDs and distinctive search anchors for the reader.
SOURCES = {
    "variants": ("log/2026-11-30.md", "8a08c1fba83658318849bf221b1d3e627d364cac",
                 "All 352 pass"),
    "soup": ("log/2026-12-01.md", "136afec7dde2f700acaf120a2af84cc6792d237e",
             "The soup failure is not explained"),
    "raw": ("log/2026-12-17/2110-highlife-from-nine-raw-cells-through-a-live.md",
            "01bb84c8b4ad78455a375c9af34fcd37d382ec48", "Where it breaks"),
    "swaps": ("log/2026-12-17/2113-can-highlife-infer-which-sensors-can-trade.md",
              "a9a103a058ab7d74c72f55f2a2619b60ac1e8e53", "835 of 1920"),
    "witness": ("log/2026-12-17/2157-swap-witness.md",
                "5e2a90e0fbcba4aa8d67fa3e2ab04e1641290c75", "511 visible answers"),
    "delivery": ("log/2026-12-17/2002-ship-the-whole-site-through-argiope-without.md",
                 "754afe43d814b2dda301221a46ee4ee75f5c5344", "Argiope"),
}
MILESTONES = {
    "variants": "Wrapping corrupted 24 LWSS variants. A larger canvas restored all 352. "
                "Copying still boards also gets zero error. Ship copy error rises from "
                "6.27% overall to 24.65% on active cells.",
    "soup": "Superseded: missing crowded cells explain soup failure. After the ship fix, "
            "94-95% of errors were on seen state/count combinations. Familiar shapes "
            "could mask failure on new configurations.",
    "raw": "With all 512 HighLife labels the three readers were exact. With 128 labels "
           "withheld they missed 57, 56 and 53. Cutting group links cost 171, 287 and 172.",
    "witness": "Two teachers agreed on 511 visible patches. All 28 swaps passed. "
               "The hidden label was wrong for the altered teacher in all eight placements. "
               "Revealing the exception left 21 swaps.",
    "swaps": "Testing sensor swaps reduced 835/1920 misses to 1/1920 on five fresh splits. "
             "Only six decisions lacked inferred labels. Seed 47 missed the empty board.",
}
LINKS = [
    dict(earlier="swaps", later="witness", relation="challenges unrestricted label transfer",
         topic="highlife-sensor-swaps",
         reason="Oppenheimer records support and challenge. An unseen exception changes "
                "correctness without changing any visible pair.",
         uncertain="This supplied asymmetric teacher leaves ordinary HighLife results intact.",
         repeat="Hide a whole orbit of patches, then reveal one witness and compare coverage."),
    dict(earlier="soup", later="raw", relation="supports the coverage warning",
         reason="Both compare success on familiar configurations with unseen arrangements.",
         uncertain="Life and HighLife differ. This cannot identify the same internal mechanism.",
         repeat="Split by exact patch, then tabulate misses by seen and unseen state/count pair."),
    dict(earlier="variants", later="swaps", relation="qualifies the near-perfect score",
         reason="A supplied transformation changes which cases training covers.",
         uncertain="Correct inferred labels leave little evidence for extrapolation without swaps.",
         repeat="Check transformed patterns against the rule, isolate untouched cases and "
                "repeat copy and all-dead baselines on active cells and the empty board."),
]


def compare(revision, entries, pins):
    """entries maps public log paths to blob IDs. Never read unreviewed bodies."""
    sources = {}
    for key, (path, expected, anchor) in SOURCES.items():
        state = ("unavailable" if pins.get(path) != expected else
                 "missing" if path not in entries else
                 "changed" if entries[path] != expected else "checked")
        sources[key] = dict(path=path, date=path[4:14], revision=BASE, blob=expected,
                            anchor=anchor, state=state)

    def valid(key):
        return sources[key]["state"] == "checked"

    candidates = []
    known = {row[0] for row in SOURCES.values()}
    for path in sorted(entries, reverse=True):
        # Only the public CA naming convention. Do not copy arbitrary text.
        if path in known or not re.fullmatch(
                r"log/20\d\d-\d\d-\d\d/\d{4}-(highlife|lwss|glider)(-[a-z0-9]+)*\.md", path):
            continue
        words = path[:-3].split("/")[-1].split("-")
        if set(words) & {"private", "personal", "thiago", "prompt", "prompts", "blind", "observer"}:
            continue
        target = "soup" if words[1] == "highlife" else "variants"
        if path[4:14] > sources[target]["date"] and valid(target):
            candidates.append(dict(path=path, date=path[4:14], revision=revision,
                                   earlier=target, reason="title only: " + words[1]))
    return dict(snapshot=revision, sources=sources,
                milestones={k: v for k, v in MILESTONES.items() if valid(k)},
                reviewed=[link for link in LINKS if valid(link["earlier"]) and valid(link["later"])],
                rejected=([dict(source="delivery", earlier="variants",
                                reason="Ship means publish a site here, not a moving Life pattern.")]
                          if valid("delivery") and valid("variants") else []),
                candidates=candidates[:20], omitted=max(0, len(candidates)-20),
                gaps=[key for key in sources if not valid(key)])


def review(repo, revision):
    def index(ref, *paths):
        rows = health.git(repo, "ls-tree", "-r", ref, "--", *paths).decode().splitlines()
        return {path: meta.split()[2] for meta, path in (row.split("\t", 1) for row in rows)
                if meta.startswith("100644 blob ")}
    current = index(revision, "log")
    try:
        pins = index(BASE, *(row[0] for row in SOURCES.values()))
    except subprocess.CalledProcessError:
        pins = {}  # Shallow checkout. Never infer support from the title.
    return compare(revision, current, pins)


def attach(report, repo, revision):
    if os.environ.get("PANDORA_HISTORIAN") == "0":
        return report
    try:
        history = review(repo, revision)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        history = dict(snapshot=revision, error=type(error).__name__)
    return dict(report, historian=history)
