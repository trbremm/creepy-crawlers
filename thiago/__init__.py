"""An advisory model with no profile, actions or external dependencies."""
from collections import Counter, defaultdict, deque

ACTIONS = ("explore", "challenge", "consolidate", "demonstrate")


class Companion:
    def __init__(self):
        self.recent = defaultdict(lambda: deque(maxlen=8))

    def observe(self, context, choice):
        if choice not in ACTIONS:
            raise ValueError("Unknown action")
        self.recent[context].append(choice)

    def explain(self, context, options):
        if not 2 <= len(options) <= len(ACTIONS) or len(set(options)) != len(options):
            raise ValueError("Offer at least two different actions")
        if not set(options) <= set(ACTIONS):
            raise ValueError("Unknown action")
        recent = self.recent.get(context, ())
        counts = Counter(recent)
        ranked = sorted(options, key=lambda a: (-counts[a], a))
        first = ranked[0]
        if len(recent) < 2:
            reason = "Too few choices in this context"
        elif 2*counts[first] <= len(recent):
            reason = "No offered action holds a strict majority"
        else:
            reason = "Recent majority only. No calibrated confidence or permission."
        guess = first if len(recent) >= 2 and 2*counts[first] > len(recent) else None
        return dict(suggestion=guess, alternative=ranked[1] if guess else None,
                    reason=reason, sample=len(recent),
                    support={a: counts[a] for a in ranked})

    def predict(self, context, options):
        return self.explain(context, options)["suggestion"]
