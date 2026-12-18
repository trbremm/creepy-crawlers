"""Synthetic, offline, advisory-only next-choice comparison. No profile access."""
from collections import Counter, defaultdict
from random import Random

ACTIONS = ("explore", "challenge", "consolidate", "demonstrate")
CONTEXTS = ("alpha", "beta", "gamma", "delta")
SEEDS = (11, 29, 47)


class CounterModel:
    """Reference scaffold. Each instance starts empty."""
    def __init__(self, pooled=False):
        self.pooled = pooled
        self.votes = defaultdict(Counter)

    def predict(self, context, options):
        counts = self.votes.get("*" if self.pooled else context, Counter())
        top = max(counts[a] for a in options)
        best = [a for a in options if counts[a] == top]
        return best[0] if top and len(best) == 1 else None

    def observe(self, context, choice):
        self.votes["*" if self.pooled else context][choice] += 1


def trial(factory, seed, *, cut=False, rotate=False, reverse=False, shift=0):
    """Use a fresh disposable model. Reveal each choice only after forecasting."""
    model = factory()
    rng = Random(seed)
    labels = rng.sample(ACTIONS, len(ACTIONS))
    correct = answered = total = 0
    predictions = []
    for _ in range(6):
        for index in rng.sample(range(len(CONTEXTS)), len(CONTEXTS)):
            options = tuple(rng.sample(ACTIONS, len(ACTIONS)))
            if reverse:
                options = options[::-1]
            query = CONTEXTS[(index + int(rotate)) % len(CONTEXTS)]
            guess = model.predict(query, options)
            if guess is not None and guess not in options:
                raise ValueError("Prediction outside offered options")
            predictions.append(guess)
            actual = labels[(index + shift) % len(labels)]
            total += 1
            answered += guess is not None
            correct += guess == actual
            if not cut:
                model.observe(CONTEXTS[index], actual)
    unseen = model.predict("unseen", ACTIONS)
    return dict(correct=correct, answered=answered, total=total,
                abstained_on_new=unseen is None, predictions=predictions)


def evaluate(factory):
    """Adapter point for a synthetic-only predictor with predict and observe."""
    rows = []
    for seed in SEEDS:
        intact = trial(factory, seed)
        reverse = trial(factory, seed, reverse=True)
        changed = trial(factory, seed, shift=1)
        cut = trial(factory, seed, cut=True)
        rotated = trial(factory, seed, rotate=True)
        pooled = trial(lambda: CounterModel(True), seed)
        rows.append(dict(seed=seed, menu_invariant=intact == reverse,
                         **{name: {k: v for k, v in row.items() if k != "predictions"}
                            for name, row in (("intact", intact), ("pooled", pooled),
                                              ("cut", cut), ("rotated", rotated),
                                              ("relabeled", changed))}))
    return rows


class Recent:
    """Keep only the most recent explicit outcome per context."""
    def __init__(self):
        self.last = {}

    def predict(self, context, options):
        guess = self.last.get(context)
        return guess if guess in options else None

    def observe(self, context, choice):
        self.last[context] = choice


def reversal(factory, seed=83):
    """Independent contexts with a midpoint label swap. Count abstentions as misses."""
    rng = Random(seed)
    labels = rng.sample(ACTIONS, len(ACTIONS))
    model = factory()
    rows = []
    for phase in range(2):
        correct = answered = 0
        for _ in range(48):
            i = rng.randrange(len(CONTEXTS))
            options = tuple(rng.sample(ACTIONS, len(ACTIONS)))
            guess = model.predict(CONTEXTS[i], options)
            if guess is not None and guess not in options:
                raise ValueError("Prediction outside offered options")
            actual = labels[(i + 2 * phase) % len(labels)]
            answered += guess is not None
            correct += guess == actual
            model.observe(CONTEXTS[i], actual)
        rows.append(dict(correct=correct, answered=answered, total=48))
    return rows


def rehearsal():
    return dict(scope="invented choices only, no owner data or authority",
                supplier="context counter scaffold", trials=evaluate(CounterModel),
                reversal_seed_83=dict(counter=reversal(CounterModel), recent=reversal(Recent)))
