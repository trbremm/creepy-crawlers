"""Synthesize small numeric programs from examples without evaluating source text."""
from itertools import product
from math import isfinite

from .recipe_hive import investigate


def run(code, values, inherited=None):
    """Bounded prefix arrays. A child can call one previously frozen binary operation."""
    def evaluate(expr, depth):
        if depth > 5:
            raise ValueError("Primitive too deep")
        if type(expr) is int and 0 <= expr < len(values):
            return values[expr]
        if not isinstance(expr, list) or not 2 <= len(expr) <= 3:
            raise ValueError("Invalid primitive")
        op, *args = expr
        a = evaluate(args[0], depth+1)
        if len(args) == 1:
            if op == "neg":
                return -a
            if op == "abs":
                return abs(a)
        else:
            b = evaluate(args[1], depth+1)
            if op == "add":
                return a+b
            if op == "mul":
                return a*b
            if op == "div" and b != 0:
                return a/b
            if op == "prior" and inherited is not None:
                return inherited(a, b)
        raise ValueError("Unknown or undefined operation")

    if not all(type(v) in (float, int) and isfinite(v) for v in values):
        raise ValueError("Expected finite inputs")
    result = evaluate(code, 0)
    if not isfinite(result):
        raise ValueError("Nonfinite output")
    return result


def expressions(arity, inherited=None):
    """Cost-bounded closure. Quotient only by a fixed calibration grid, never answers."""
    if arity not in (2, 3):
        raise ValueError("Expected two or three columns")
    grid = list(product(range(-2,3), repeat=arity))
    seen = set()
    layers = []
    for cost in range(4 if arity == 2 else 2):
        layer = []

        def save(expr):
            key = tuple(run(expr, point, inherited) for point in grid)
            if key not in seen:
                seen.add(key)
                layer.append(expr)

        if not cost:
            for i in range(arity):
                save(i)
            if inherited is not None:
                for i, j in product(range(arity), repeat=2):
                    if i != j:
                        save(["prior", i, j])
        else:
            for expr in layers[-1]:
                for op in ("abs", "neg"):
                    save([op, expr])
            for i in range(cost):
                for left, right in product(layers[i], layers[cost-1-i]):
                    for op in ("add", "mul"):
                        save([op, left, right])
        layers.append(layer)
        yield from layer
    # Positive scales are a separate declared input contract.
    if arity == 3:
        for value in layers[0]:
            for scale in range(arity):
                yield ["div", value, scale]


def learn(rows, parents=None):
    """Only supplied numeric observations enter. Exclude undefined candidates."""
    if not rows or len(rows) > 64:
        raise ValueError("Expected 1 to 64 observations")
    arity = len(rows[0][0])
    truth = {}
    for i, (args, answer) in enumerate(rows):
        if len(args) != arity or type(answer) not in (int,float) or not isfinite(answer):
            raise ValueError("Invalid observation")
        truth[str(i)] = round(answer, 10)
    predictions, programs = {}, {}
    total = 0
    for parent in ([None] if parents is None else parents):
        def previous(x, y):
            return run(parent, (x, y))
        inherited = previous if parent is not None else None
        for code in expressions(arity, inherited):
            total += 1
            try:
                values = {str(i):round(run(code, args, inherited), 10)
                          for i,(args, _) in enumerate(rows)}
            except ValueError:
                continue
            if values["0"] == truth["0"]:
                key = str(total)
                programs[key] = code if parent is None else dict(parent=parent, child=code)
                predictions[key] = values
    if len(programs) > 128:
        raise ValueError("Too many survivors for the hive")
    result = investigate(predictions, truth)
    survivors = [programs[key] for key in result["candidates"]]
    return dict(search=total, seeded=len(programs), status=result["status"],
                questions=result["examples"], survivors=survivors,
                rows=[[list(args), answer] for args,answer in rows])


def unique(report):
    if report["status"] != "resolved" or len(report["survivors"]) != 1:
        raise ValueError("No unique primitive")
    return report["survivors"][0]
