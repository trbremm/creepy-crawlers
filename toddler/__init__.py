"""Toddler asks for an observation that separates competing explanations."""
from collections import Counter


def demo():
    """Moving mark, two familiar Genesis scenes. No reversed answer included."""
    return {"target": "the mark's endpoint", "cases": [
        {"when": {"start": "0", "direction": "clockwise"}, "answer": "3"},
        {"when": {"start": "3", "direction": "anticlockwise"}, "answer": "0"},
    ]}


def _label(value):
    return isinstance(value, str) and bool(value.strip())


def _mapping(value, fields=None):
    if not isinstance(value, dict) or not value or not all(
        _label(k) and _label(v) for k, v in value.items()
    ):
        raise ValueError("Use a nonempty object of string labels.")
    if fields is not None and value.keys() != fields:
        raise ValueError("Use the same keys in every row.")


def _rows(problem):
    if not isinstance(problem, dict) or not _label(problem.get("target")):
        raise ValueError("Give the quantity to predict in target.")
    cases = problem.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("Give at least one case.")
    fields = names = None
    seen = set()
    for i, row in enumerate(cases):
        if not isinstance(row, dict) or row.keys() - {"when", "answer", "predictions", "cost"}:
            raise ValueError("Cases support when, answer, predictions and cost.")
        if i == 0:
            explicit = "predictions" in row
        _mapping(row.get("when"), fields)
        fields = row["when"].keys()
        if "answer" in row and not _label(row["answer"]):
            raise ValueError("Use a nonempty string for each answer.")
        if "cost" in row:
            if not explicit or type(row["cost"]) is not int or row["cost"] <= 0:
                raise ValueError("Use positive integer costs on explicit experiments.")
        if explicit:
            _mapping(row.get("predictions"), names)
            names = row["predictions"].keys()
            key = frozenset(row["when"].items())
            if key in seen:
                raise ValueError("Duplicate explicit probe. Record its answer in place.")
            seen.add(key)
        elif "predictions" in row or "answer" not in row:
            raise ValueError("Supply answers for inference or predictions for every case.")
    if explicit:
        if "available" in problem:
            raise ValueError("Explicit rows already specify availability. Omit unavailable probes.")
        return cases, sorted(names)

    # Fit one lookup per field. Exclude fields with contradictory examples.
    tables = {}
    for field in sorted(fields):
        table = {}
        for case in cases:
            value, actual = case["when"][field], case["answer"]
            if table.setdefault(value, actual) != actual:
                break
        else:
            tables[field] = table

    probes = []
    known = {frozenset(c["when"].items()) for c in cases}
    if "available" in problem:
        available = problem["available"]
        if not isinstance(available, list):
            raise ValueError("Use a list of available experiments.")
        for option in available:
            if not isinstance(option, dict) or option.keys() - {"when", "cost"}:
                raise ValueError("Available experiments take when and optional cost.")
            when = option.get("when")
            _mapping(when, fields)
            key = frozenset(when.items())
            if key in known:
                raise ValueError("Available experiments must be distinct and unobserved.")
            known.add(key)
            cost = option.get("cost", 1)
            if type(cost) is not int or cost < 1:
                raise ValueError("Use a positive integer cost.")
            if any(when[k] not in t for k, t in tables.items()):
                raise ValueError("An inferred rule cannot predict an unseen value.")
            probes.append(dict(when=dict(when), cost=cost,
                               predictions={k: t[when[k]] for k, t in tables.items()}))
        return probes, list(tables)
    for case in cases:
        for field in tables:
            for value in sorted(tables[field]):
                when = {**case["when"], field: value}
                key = frozenset(when.items())
                if key not in known:
                    known.add(key)
                    probes.append({"when": when, "predictions": {
                        k: t[when[k]] for k, t in tables.items()
                    }})
    return probes, list(tables)


def ask(problem):
    """Report one question, or why this evidence offers no useful question."""
    rows, names = _rows(problem)
    budget = problem.get("budget")
    if "budget" in problem and (type(budget) is not int or budget < 0):
        raise ValueError("Budget must be a nonnegative integer.")
    for row in rows:
        if "answer" in row:
            names = [n for n in names if row["predictions"][n] == row["answer"]]
    result = dict(remaining=names, probe=None, predictions={}, question=None)
    if not names:
        return dict(result, status="contradiction", reason="No candidate fits all observations.")
    if len(names) == 1:
        return dict(result, status="resolved", reason="Only one candidate remains in this model family.")
    if budget is not None or any("cost" in row for row in rows):
        from .planner import plan
        choices = [{"cost": 1, **row} for row in rows if "answer" not in row]
        decision = plan(names, choices, budget)
        index = decision.pop("index")
        result.update(decision, budget=budget)
        if index is None:
            separating = any(len({r["predictions"][n] for n in names}) > 1 for r in choices)
            if separating:
                return dict(result, status="unaffordable",
                            reason="Every separating experiment exceeds the remaining budget.")
            return dict(result, status="indistinguishable",
                        reason="No available probe separates these candidates.")
        chosen = choices[index]
        result.update(probe=dict(chosen["when"]), cost=chosen["cost"],
                      predictions={n: chosen["predictions"][n] for n in names})
        reason = (f"Spend {chosen['cost']} now. Maximum candidates left after the plan "
                  f"= {decision['worst_remaining']}. Maximum total cost = {decision['worst_cost']}.")
        return _question(problem, result, reason)

    # Minimize the largest possible surviving group. First generated row wins ties.
    worst = len(names)
    for row in rows:
        if "answer" in row:
            continue
        forecasts = {n: row["predictions"][n] for n in names}
        size = max(Counter(forecasts.values()).values())
        if size < worst:
            worst = size
            result.update(probe=dict(row["when"]), predictions=forecasts)
    if worst == len(names):
        return dict(result, status="indistinguishable",
                    reason="No available probe separates these candidates.")
    return _question(problem, result,
                     f"At most {worst} of {len(names)} candidates can survive one exact answer.")


def _question(problem, result, reason):
    where = ", ".join(f"{k} = {v}" for k, v in sorted(result["probe"].items()))
    return dict(result, status="ask", question=f"With {where}, what is {problem['target']}?",
                reason=reason)


def answer(problem, value):
    """Return a new problem with the current probe answered. Keep the original."""
    current = ask(problem)
    if current["status"] != "ask" or not _label(value):
        raise ValueError("Need an open question and a nonempty string answer.")
    cases = problem["cases"]
    probe = current["probe"]
    if "worst_cost" in current:
        # Keep inferred forecasts fixed and carry only the committed plan budget.
        if "predictions" not in cases[0]:
            cases, _ = _rows(problem)
            problem = dict(problem, observations=problem["cases"])
            problem.pop("available", None)
        problem = dict(problem, budget=current["worst_cost"] - current["cost"])
    if "predictions" in cases[0]:
        cases = [dict(c, answer=value) if c["when"] == probe else c for c in cases]
    else:
        cases = cases + [{"when": probe, "answer": value}]
    return dict(problem, cases=cases)
