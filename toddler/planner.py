"""Exact worst-case experiment planning for small deterministic panels."""
from functools import cache
from math import inf


def plan(names, rows, budget):
    """Minimize worst surviving count, then worst total cost, then row index.

    Supply only feasible unanswered rows. A plan with index None stops.
    To follow its cost guarantee, replan each branch with the guaranteed
    worst_cost minus the price already paid for the selected probe.
    """
    if len(names) > 10 or len(rows) > 32:
        raise ValueError("Planning supports at most 10 candidates and 32 probes.")
    if len(set(names)) != len(names):
        raise ValueError("Candidate names must be distinct.")
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("Budget must be a nonnegative integer.")

    # Each possible answer selects a subset of the surviving candidates.
    probes = []
    for row in rows:
        cost = row.get("cost")
        if type(cost) is not int or cost <= 0:
            raise ValueError("Each probe needs a positive integer cost.")
        predictions = row.get("predictions")
        groups = {}
        for i, name in enumerate(names):
            if not isinstance(predictions, dict) or name not in predictions:
                raise ValueError("Missing prediction for a surviving candidate.")
            reply = predictions[name]
            groups[reply] = groups.get(reply, 0) | (1 << i)
        probes.append((cost, tuple(groups.values())))
    if budget is None:
        budget = sum(cost for cost, _ in probes)

    @cache
    def cheapest(mask, cap):
        # Holding the cap fixed avoids overpaying for a finer distinction
        # on one branch when a different branch determines the worst case.
        if mask.bit_count() <= cap:
            return 0, None
        best, choice = inf, None
        for index, (cost, groups) in enumerate(probes):
            if cost > budget or cost >= best:
                continue
            children = [mask & group for group in groups if mask & group]
            if len(children) < 2:
                # A previously asked row is always constant here.
                continue
            total = cost + max(cheapest(child, cap)[0] for child in children)
            if total < best:
                best, choice = total, index
        return best, choice

    full = (1 << len(names)) - 1
    for cap in range(1, len(names)):
        cost, index = cheapest(full, cap)
        if cost <= budget:
            return dict(index=index, worst_remaining=cap, worst_cost=cost)
    return dict(index=None, worst_remaining=len(names), worst_cost=0)
