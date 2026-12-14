"""Handwritten experimental parts. Hypotheses are IDs, columns are predictions."""
from collections import Counter
from dataclasses import dataclass


@dataclass
class Scientist:
    live: tuple

    def choose(self, tests, costs):
        """Cheapest distinguishing test, breaking cost ties by worst survivors."""
        choices = []
        for name, row in tests.items():
            sizes = Counter(row[h] for h in self.live)
            if len(sizes) > 1:
                choices.append((costs[name], max(sizes.values()), name))
        return min(choices)[2] if choices else None

    def observe(self, row, answer):
        self.live = tuple(h for h in self.live if row[h] == answer)
        return self.live  # empty means the model set failed


def diagnose(models, tests, observe, order=None):
    """External observer answers only the selected questions."""
    mind = Scientist(tuple(models))
    costs = dict.fromkeys(tests, 1)
    trace = []
    for i in range(len(tests)):
        if len(mind.live) <= 1:
            break
        name = order[i] if order else mind.choose(tests, costs)
        if name is None:
            break
        answer = observe(name)
        trace.append((name, answer, mind.observe(tests[name], answer)))
    return trace
