"""Finite value of information over Boolean observations, with an explicit outside option."""
from functools import lru_cache


class Planner:
    def __init__(self, rows, target, prices, wrong=100, abstain=35):
        if not 1 <= len(rows) <= 64 or len(prices) > 16 or target in prices:
            raise ValueError("Check prior size, question count and target isolation")
        if any(type(v) is not int or v < 0 for v in [wrong, abstain, *prices.values()]):
            raise ValueError("Losses must be nonnegative integers")
        keys = [target, *prices]
        if any(type(row.get(k)) is not bool for row in rows for k in keys):
            raise ValueError("Missing or non-Boolean evidence")
        self.target, self.prices = target, dict(prices)
        self.wrong, self.abstain = wrong, abstain
        self.all = (1 << len(rows))-1
        self.mask = {k: sum(1 << i for i, row in enumerate(rows) if row[k]) for k in keys}
        self.solve = lru_cache(maxsize=8192)(self._solve)

    def _solve(self, mask, depth):
        # Total loss over matching rows keeps all comparisons exact.
        n = mask.bit_count()
        yes = (mask & self.mask[self.target]).bit_count()
        best, answer, ask = self.abstain*n, None, None
        if min(yes, n-yes)*self.wrong < best:
            best, answer = min(yes, n-yes)*self.wrong, yes > n-yes
        stop = best
        if depth and best:
            for k, price in self.prices.items():
                hit = mask & self.mask[k]
                if not hit or hit == mask or price*n >= best:
                    continue
                total = price*n + self.solve(hit, depth-1)[0] + self.solve(mask ^ hit, depth-1)[0]
                if total < best:
                    best, answer, ask = total, None, k
        return best, answer, ask, stop, yes

    def decide(self, seen, budget):
        if type(budget) is not int or not 0 <= budget <= 3:
            raise ValueError("Budget must be 0 to 3")
        mask = self.all
        for key, bit in seen.items():
            if key not in self.prices or type(bit) is not bool:
                raise ValueError("Unknown observation")
            mask &= self.mask[key] if bit else ~self.mask[key]
        total, answer, ask, stop, yes = self.solve(mask, budget)
        n = mask.bit_count()
        action = "ask" if ask is not None else "abstain" if answer is None else "answer"
        return dict(action=action, answer=answer, ask=ask, support=n, yes=yes,
                    stop=stop/n if n else self.abstain, expected=total/n if n else self.abstain)


def investigate(planner, paid, budget=3, policy="plan"):
    if policy not in ("plan", "never", "always", "ordered", "one"):
        raise ValueError("Unknown policy")
    seen, log = {}, []
    planner.decide(seen, budget)
    while True:
        left = budget-len(log)
        depth = 0 if policy == "never" else min(1, left) if policy == "one" else left
        step = planner.decide(seen, depth)
        key = step["ask"]
        if left and (policy == "ordered" or (policy == "always" and key is None)):
            key = next((k for k in planner.prices if k not in seen), None)
        if key is None:
            return dict(answer=step["answer"], stop=step, log=log,
                        spent=sum(item["price"] for item in log))
        seen[key] = paid(key)
        log.append(dict(decision=step, asked=key, price=planner.prices[key], observed=seen[key]))


class Payoff:
    """Optional gate for a stream of comparable tasks with post-decision feedback."""

    def __init__(self):
        from collections import deque
        self.window = deque(maxlen=8)

    def estimate(self, proposed):
        measured = [loss for loss in self.window if loss is not None]
        return (sum(measured) + 2*proposed) / (len(measured)+2)

    def decide(self, planner, budget=3):
        plan = planner.decide({}, budget)
        estimate = self.estimate(plan["expected"])
        return dict(defer=plan["action"] == "ask" and estimate > planner.abstain,
                    estimate=estimate, expected=plan["expected"],
                    measured=sum(x is not None for x in self.window))

    def feedback(self, paid_loss):
        if paid_loss is not None and (type(paid_loss) is not int or paid_loss < 0):
            raise ValueError("Expected the realized integer loss or no paid observation")
        self.window.append(paid_loss)
