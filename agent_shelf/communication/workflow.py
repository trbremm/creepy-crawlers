"""Pandora shadow exercises. Cases never run tools or change the registry."""

from .experiments import marks, score
from .protocol import BASE, GENES

ASSIGNMENTS = [
    (
        "Review evidence before closing a claim",
        ("claimed_count", "verified_count", "retries", "independent_runs"),
    ),
    ("Choose the faster tool for a lookup", ("scan_ms", "index_ms", "catalog_size", "build_ms")),
    (
        "Hand off the prediction and the observed measurement",
        ("predicted_ms", "measured_ms", "seed", "cause"),
    ),
]


def shadow(dev, validation, transfer, run):
    decisions = []
    for i, (goal, fields) in enumerate(ASSIGNMENTS):

        def examples(records, goal=goal, fields=fields, i=i):
            return [
                dict(c, subject=goal, fields=fields)
                for c in records
                if c["family"] == ("review", "timing", "research")[i]
            ]

        training = examples(dev)
        original = [run(c, BASE, "original") for c in training]
        error = next(
            ((row, j) for row in original for j, ok in enumerate(marks(row)) if not ok), None
        )
        if error is None:
            decisions.append({"goal": goal, "status": "No development failure"})
            continue
        row, j = error
        hint = fields[1 if j == 2 else 0]
        neighbors = [BASE[:k] + "1" + BASE[k + 1 :] for k in range(len(GENES))]

        def evaluate(data, g, label, hint=hint):
            return [run(c, g, label, hint) for c in data]

        def quality(g):
            s = score(evaluate(examples(validation), g, "candidate-" + g))
            return -s["accuracy"], s["tokens"]

        selected = min([BASE, *neighbors], key=quality)
        exam = examples(transfer)
        before = score(evaluate(exam, BASE, "current"))
        after = score(evaluate(exam, selected, "shadow"))
        decisions.append(
            {
                "goal": goal,
                "witness": row["case"]["id"],
                "failed_question": row["questions"][j],
                "hint": hint,
                "selected": selected,
                "before": before,
                "after": after,
                "status": "retain for study"
                if after["accuracy"] > before["accuracy"]
                else "reject",
            }
        )
    return decisions
