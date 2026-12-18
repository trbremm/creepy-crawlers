"""One additional observed scenario, held fixed over two test worlds."""
import json

from .curiosity import Planner
from .curiosity_lab import PAIRS, GROUPS, experience, readers, offer, summarize
from .self_study import laboratory


def transfer(index=1):
    with laboratory() as entries:
        base = experience(entries)
        probe = readers(entries, 0)(GROUPS[0], True)
        added = {k: probe(k) for k in PAIRS}
        fresh = readers(entries, index)
        scores, examples = {}, {}
        for name, rows, budget in (("original", base, 3), ("duplicate", base+[base[0]], 3),
                                   ("expanded", base+[added], 3), ("short", base+[added], 2)):
            models = {q: Planner(rows, q, {k: 5 for k in PAIRS if k != q}) for q in PAIRS}
            scores[name] = {}
            for extra, world in enumerate(("ordinary", "reserve")):
                trials = [offer(model, fresh(group, bool(extra)), budget)
                          for model in models.values() for group in GROUPS]
                scores[name][world] = summarize(trials)
                if name == "expanded":
                    examples[world] = trials[:2]
        return dict(added=added, scores=scores, examples=examples)


if __name__ == "__main__":
    print(json.dumps(transfer(), indent=1))
