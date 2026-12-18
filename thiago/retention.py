"""An experimental, advisory reader. Time advances only on a comparable reveal."""
from collections import Counter, deque
from . import ACTIONS


class Trace:
    def __init__(self):
        self.current = self.candidate = self.sleeping = self.period = None
        self.remaining = 0
        self.history = deque(maxlen=40)
        self.visits = 0

    def update(self, choice, options, address, rhythm):
        self.history.append(choice)
        self.visits += 1
        prior = self.sleeping
        if self.sleeping is not None:
            self.remaining -= 1
            if not self.remaining:
                self.sleeping = None
        if choice == self.current:
            self.candidate = None
        elif choice == self.candidate or choice == prior:
            old = self.current
            self.current = choice
            self.candidate = self.period = self.sleeping = None
            self.remaining = 0
            if old and address != "erase":
                if address == "rotate":
                    ordered = sorted(options)
                    old = ordered[(ordered.index(old)+1) % len(ordered)]
                self.sleeping = old
                self.remaining = 8
        else:
            self.candidate = choice
        if not rhythm or not self.current:
            return
        if self.period:
            target, gap, due, misses = self.period
            if self.visits == due:
                misses = 0 if choice == target else misses+1
                self.period = (target, gap, due+gap, misses) if misses < 2 else None
        if choice != self.current:
            times = [i for i, x in enumerate(self.history) if x == choice][-4:]
            if len(times) == 4:
                gaps = [b-a for a, b in zip(times, times[1:])]
                if len(set(gaps)) == 1 and 2 <= gaps[0] <= 12:
                    self.period = (choice, gaps[0], self.visits+gaps[0], 0)

    def explain(self, menu):
        counts = Counter(self.history)
        pick = self.current
        reason = "Two matching observations required"
        if pick:
            reason = "Held convention"
            if self.candidate:
                reason = "Holding through one contradiction"
            if self.period and self.period[2] == self.visits+1:
                reason = "Repeated interval, provisional exception"
                pick = self.period[0]
        other = sorted((a for a in menu if a != pick), key=lambda a: (-counts[a], a))
        return dict(suggestion=pick, alternative=other[0] if pick else None,
                    reason=reason, sample=len(self.history), visits=self.visits,
                    support={a: counts[a] for a in sorted(menu)},
                    pending=self.candidate, dormant=self.sleeping, remaining=self.remaining,
                    interval=self.period[1] if self.period else None,
                    active=sum(x is not None for x in
                               (self.current, self.candidate, self.sleeping, self.period)))


class Adaptive:
    def __init__(self, address="keep", rhythm=True):
        if address not in {"keep", "erase", "rotate"}:
            raise ValueError("Invalid trace intervention")
        self.traces = {}
        self.address = address
        self.rhythm = rhythm

    @staticmethod
    def key(context, options):
        if not 2 <= len(options) <= len(ACTIONS) or len(set(options)) != len(options):
            raise ValueError("Offer at least two different actions")
        if not set(options) <= set(ACTIONS):
            raise ValueError("Unknown action")
        return context, tuple(sorted(options))

    def observe(self, context, choice, options=ACTIONS):
        key = self.key(context, options)
        if choice not in options:
            raise ValueError("Unlisted choice")
        self.traces.setdefault(key, Trace()).update(choice, options, self.address, self.rhythm)

    def explain(self, context, options):
        key = self.key(context, options)
        return self.traces.get(key, Trace()).explain(options)

    def predict(self, context, options):
        return self.explain(context, options)["suggestion"]
