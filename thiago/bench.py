"""Only invented events. Never import local storage."""
import json
from random import Random

from oppenheimer.thiago import ACTIONS, CONTEXTS, CounterModel, evaluate
from . import Companion


class Recent:
    def __init__(self, pooled=False):
        self.last = {}
        self.pooled = pooled

    def predict(self, context, options):
        value = self.last.get("*" if self.pooled else context)
        return value if value in options else None

    def observe(self, context, choice):
        self.last["*" if self.pooled else context] = choice


def synthetic(reversal=False):
    rng = Random(811)
    labels = rng.sample(ACTIONS, 4)
    for t in range(240):
        index = rng.randrange(4)
        actual = labels[(index + 2*int(reversal and t >= 120)) % 4]
        noise = rng.random()
        alternate = rng.choice([a for a in ACTIONS if a != actual])
        menu = tuple(rng.sample(ACTIONS, 4))
        yield CONTEXTS[index], menu, alternate if not reversal and noise < .2 else actual


def score(factory, reversal):
    model = factory()
    history = []
    for context, menu, choice in synthetic(reversal):
        guess = model.predict(context, menu)
        if guess is not None and guess not in menu:
            raise ValueError("Invalid prediction")
        history.append((guess == choice, guess is not None))
        model.observe(context, choice)

    def totals(rows):
        return dict(correct=sum(x for x, _ in rows), answered=sum(y for _, y in rows),
                    total=len(rows))

    result = totals(history)
    if reversal:
        result["first16AfterChange"] = totals(history[120:136])
    return result


def report():
    models = dict(pilot=Companion, counter=CounterModel, pooled=lambda: CounterModel(True),
                  recent=Recent, globalRecent=lambda: Recent(True))
    return dict(scope="synthetic only", kit=evaluate(Companion), seed=811,
                independent={k: score(f, False) for k, f in models.items()},
                reversal={k: score(f, True) for k, f in models.items()})


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
