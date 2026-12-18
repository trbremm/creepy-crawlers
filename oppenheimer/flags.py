"""Same evidence rules for the offline monitor and interactive handoffs."""


def summarize(groups):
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
