"""Explicit handoffs. Group by question, never by majority vote."""
from collections import defaultdict
import json
import re
from .recall import HOME, git, read

FIELDS = {"topic", "intent", "intervention", "observation", "interpretation",
          "uncertainty", "next_test", "source", "revision", "outcome", "audience"}


def validate(card):
    if set(card) != FIELDS or any(not isinstance(v, str) or not v.strip() for v in card.values()):
        raise ValueError(f"Expected nonempty strings for {sorted(FIELDS)}")
    if (not re.fullmatch(r"[a-z0-9][a-z0-9-]*", card["topic"])
            or card["outcome"] not in {"supports", "challenges", "open"}
            or not re.fullmatch(r"log/\d{4}-\d\d-\d\d/[\w.-]+\.md", card["source"])
            or not re.fullmatch("[0-9a-f]{40}", card["revision"])):
        raise ValueError(f"Invalid handoff for {card['topic']}")
    if git("cat-file", "-t", card["revision"]).strip() != b"commit":
        raise ValueError("Expected a commit")
    return git("rev-parse", "--verify", card["revision"] + ":" + card["source"]).strip()


def remember(card, directory=HOME / "memory"):
    validate(card)
    directory.mkdir(exist_ok=True)
    name = card["topic"] + "-" + card["revision"][:12] + "-" + card["source"].split("/")[-1][:-3]
    path = directory / (name + ".json")
    with path.open("x", encoding="utf-8") as f:
        f.write(json.dumps(card, indent=2, ensure_ascii=False) + "\n")
    return path


def consolidate(directory=HOME / "memory", revision="HEAD"):
    groups = defaultdict(list)
    for path in sorted(directory.glob("*.json")):
        card = json.loads(read(path))
        blob = validate(card)
        current = git("ls-tree", revision, "--", card["source"]).split()
        groups[card["topic"]].append(dict(card, evidence=blob.decode(),
                                           stale=not current or current[2] != blob))
    result = []
    for topic, cards in groups.items():
        labels = {c["outcome"] for c in cards}
        unique = len({c["evidence"] for c in cards})
        flags = []
        if unique < len(cards):
            flags.append("repeated source")
        if {"supports", "challenges"} <= labels:
            flags.append("conflict")
        if any(c["stale"] for c in cards):
            flags.append("source changed")
        if "open" in labels:
            flags.append("unresolved")
        result.append(dict(topic=topic, flags=flags, distinct_blobs=unique, cards=cards))
    return result
