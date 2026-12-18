"""Evaluate the frozen outputs outside the worker. No hints during a batch."""
import json
from pathlib import Path
from .research_tasks import TASKS, SEEDS, world, truth
from .research_trial import ARMS

HERE = Path(__file__).parent


def grade(outputs):
    if set(outputs) != set(ARMS):
        raise ValueError("Incomplete trial")
    expected = {m: [truth(m, world(s)) for s in SEEDS] for _, m, _ in TASKS}
    rows = []
    for arm, answers in outputs.items():
        for i, (task, answer) in enumerate(zip(TASKS, answers, strict=True)):
            block, target, _ = task
            method, counts = answer
            correct = method == target and counts == expected[target]
            rows.append(dict(task=i+1, block=block, arm=arm, method=method, counts=counts,
                             result="pass" if correct else "wrong" if method else "abstain"))
    return rows, expected


if __name__ == "__main__":
    rows, expected = grade(json.loads((HERE/"trial_answers.json").read_text()))
    print(expected)
    for arm in ARMS:
        print(arm, [(r["task"], r["result"]) for r in rows if r["arm"] == arm])
