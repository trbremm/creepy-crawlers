"""Draft open Mirror cards from the links and observations Pandora actually has."""
try:
    from mirror.review import QUESTIONS
except ModuleNotFoundError as exc:
    if exc.name not in ("mirror", "mirror.review"):
        raise
    QUESTIONS = dict.fromkeys(("emergence", "self_similarity", "scale", "intelligence"))


def reflect(data):
    cards = {}

    def add(level, source, supplied, interaction, invariant, growth, choice):
        test = interaction if source else f"Locate a {level} implementation for {data['operation']}."
        card = {"claim": f"{level} preserves the operation {data['operation']}",
                "supplied": supplied if source else "No mapped source", "next": test}
        for axis, probe in zip(("emergence", "self_similarity", "scale", "intelligence"),
                               (interaction, invariant, growth, choice)):
            card[axis] = {"status": "open", "reason": probe}
        cards[level] = {"source": source, "card": card}

    add("part", data["part"], "Written contract and instructions",
        "Remove the part and compare the downstream result.",
        "Can the enclosing board accept and return the same types?",
        "Repeat the part on a longer record and count calls.",
        "Change one observation. Which output changes?")
    add("board", data["uses"], "Declared wiring and step order",
        "Bypass one listed call. Does the final reply change?",
        "Replace a call with a sub-board using the same ports.",
        "Double the calls and measure context and error growth.",
        "Trace the changed part output to the receiving step.")
    add("role", data["role"], "Written duties and stopping rule",
        "Hold the record fixed and remove the role's extra instructions.",
        "Compare the role and board on the same disputed case.",
        "Give the role twice as many cases with the same decision rule.",
        "Which evidence changes the role's decision?")
    add("volume", data["volume"], "Mapped implementation",
        "Disconnect the local join while holding inputs fixed.",
        "Can a group replace one unit at the same ports?",
        "Vary density and measure output error and latency.",
        "Does a changed signal alter the downstream action?")
    add("replay", data["replay"], "Recorded reads and an exact comparator",
        "Hold both reads fixed and replace the comparator.",
        "Compare intermediate reads as well as final actions.",
        "Increase history length and measure errors and cost.",
        "Flip the trace bit alone. Does the action follow the reference?")

    comparisons = {}
    if "case" in data:
        case = data["case"]
        for variant in ("placed", "shared"):
            comparisons[variant] = {
                key: case[variant][key] == case["reference"][key]
                for key in ("read", "action")}
        if any(not match["read"] for match in comparisons.values()):
            cards["replay"]["card"]["next"] = "Hold one read at its reference value and vary the other."
    original = cards.copy()
    cards.clear()
    for level, port in data.get("ports", {}).items():
        add(level, port["source"], port["status"] + " / " + port["scope"],
            "Remove the adapter. Which consumer loses its input?",
            "Substitute the adjacent level. Compare intermediate values and final output.",
            "Double the input count and measure time and disagreements.",
            "Change one input while preserving the original request and limits.")
    return {"levels": original, "ports": cards, "matches_reference": comparisons, "questions": dict(QUESTIONS)}


def summary(report, expand):
    yield "Mirror · Open review. Mapped sources alone cannot establish behavior."
    for variant, match in report["matches_reference"].items():
        if not match["read"] and match["action"]:
            yield f"{variant} · matching action hides a read mismatch"
        else:
            yield f"{variant} · " + ", ".join(
                f"{key} {'matches' if ok else 'differs'}" for key, ok in match.items())
    if not expand:
        yield "Ego · Price a targeted review with ego check 011 2 or ego notice board 4 0.5."
        yield "Use mirror with the same arguments for the checks at each level."
        return
    for level, row in {**report["levels"], **report["ports"]}.items():
        card = row["card"]
        yield f"{level} · {card['supplied']}"
        if row["source"]:
            for axis in report["questions"]:
                yield f"  {axis.replace('_', ' ')} · {card[axis]['reason']}"
        else:
            yield "  " + card["next"]
    if report["matches_reference"]:
        yield "Next replay check · " + report["levels"]["replay"]["card"]["next"]
