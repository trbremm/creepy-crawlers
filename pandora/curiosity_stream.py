"""A disposable forecast ledger. No live user data, free test labels or permanent policy."""
from collections import Counter
import json
from random import Random

from .curiosity import Payoff, Planner
from .curiosity_lab import PAIRS, GROUPS, experience, readers, offer
from .self_study import laboratory

SEEDS = (151, 157, 163)


def stream(seed, models, fresh, mixed=False):
    rng = Random(seed)
    events = []
    for reserve in (False, True, False):
        batch = [(q, g, reserve) for q in PAIRS for g in GROUPS]
        rng.shuffle(batch)
        events.extend(batch)
    if mixed:
        rng.shuffle(events)
    memory = Payoff()
    blocks = []
    for start in range(0, len(events), 150):
        scores = Counter(skips=0, earlySkips=0, correct=0, wrong=0, questions=0)
        baseline = []
        switches = []
        for i, (q, g, extra) in enumerate(events[start:start+150]):
            planner = models[q]
            decision = memory.decide(planner)
            if decision["defer"]:
                memory.feedback(None)
                scores["skips"] += 1
                scores["loss"] += planner.abstain
                scores["earlySkips"] += i < 8
                if not i or not switches or switches[-1]["ask"]:
                    switches.append(dict(offset=i, ask=False, estimate=decision["estimate"]))
            else:
                row = offer(planner, fresh(g, extra))
                scores["questions"] += len(row["log"])
                scores["loss"] += row["loss"]
                scores["wrong"] += row["answer"] is not None and row["actual"] != row["answer"]
                scores["correct"] += row["actual"] == row["answer"]
                memory.feedback(row["loss"] if row["log"] else None)
                if not i or not switches or not switches[-1]["ask"]:
                    switches.append(dict(offset=i, ask=True, estimate=decision["estimate"]))
            # Separate evaluator. Its observations never reach the decision process.
            ref = offer(planner, fresh(g, extra))
            baseline.append(ref["loss"])
        scores["alwaysPlan"] = sum(baseline)
        scores["abstain"] = len(baseline)*35
        # Mean over all random permutations with the same number of skips.
        n = scores["skips"]
        matched = scores["alwaysPlan"]*(1-n/len(baseline)) + 35*n
        blocks.append(dict(**scores, matchedRandomLoss=round(matched, 4),
                           switches=switches))
    return dict(seed=seed, blocks=blocks)


def report(index=1):
    with laboratory() as entries:
        rows, fresh = experience(entries), readers(entries, index)
        planners = {q: Planner(rows, q, {k: 5 for k in PAIRS if k != q}) for q in PAIRS}
        return {name: [stream(seed, planners, fresh, flag) for seed in SEEDS]
                for name, flag in (("blocked", False), ("mixed", True))}


if __name__ == "__main__":
    print(json.dumps(report(), indent=1))
