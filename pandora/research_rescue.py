"""Post-freeze Codex interventions. These are replayed decisions, never GPT calls."""
from collections import Counter
import json
from .research_grade import grade, HERE
from .research_tasks import SEEDS, world
from .research_trial import ARMS, measure

# Explicit post-test help for the union of misses. No access from the first-pass worker.
HELP = {
    4: "forecast", 5: "recover", 6: "swap", 7: "swap", 8: "recover", 9: "forecast",
    10: "recover", 11: "forecast", 12: "swap", 13: "forecast", 14: "swap", 15: "recover",
    16: "flip", 17: "flip", 18: "flip",
}


def crossings(rows):
    """Missing fourth supplier, written after the first attempts were committed."""
    outputs = dict(rows)
    return sum(outputs[x ^ (1 << bit)] != y for x, y in rows for bit in range(9))


def complete(outputs):
    rows, expected = grade(outputs)
    repaired = []
    summary = {}
    for arm in ARMS:
        batch = [r for r in rows if r["arm"] == arm]
        counts = Counter(r["result"] for r in batch)
        used = []
        answers = []
        for r in batch:
            if r["result"] == "pass":
                answers.append([r["method"], r["counts"]])
                continue
            method = HELP[r["task"]]
            used.append(r["task"])
            answers.append([method, [crossings(world(s)) if method == "flip" else
                                     measure(method, world(s)) for s in SEEDS]])
        repaired.append((arm, answers))
        summary[arm] = dict(passed=counts["pass"], wrong=counts["wrong"],
                            abstain=counts["abstain"], assisted_tasks=used,
                            assisted_count=len(used), examples=0 if arm == "public" else 3)
    final, _ = grade(dict(repaired))
    for arm in ARMS:
        summary[arm]["final_passes"] = sum(r["result"] == "pass" and r["arm"] == arm for r in final)
    return dict(counts=expected, summary=summary)


if __name__ == "__main__":
    print(json.dumps(complete(json.loads((HERE/"trial_answers.json").read_text())), indent=2))
