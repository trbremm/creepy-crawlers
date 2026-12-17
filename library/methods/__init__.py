"""Small numerical methods over rows of inputs followed by one measured output."""
from itertools import permutations
import math
from statistics import linear_regression

from . import genome


def difference(rows):
    """Compare two traces for disagreement and measure the largest absolute error."""
    errors = list(map(abs, genome.errors(rows)))
    return dict(first_difference=next((i for i, e in enumerate(errors) if e), None),
                max_error=max(errors), mean_error=math.fsum(errors)/len(rows))


def line(rows):
    """Fit a straight line to x,y pairs and measure the worst residual."""
    if len({x for x, y in rows}) < 2:
        return dict(identified=False)
    m, b = linear_regression(*zip(*rows))
    return dict(identified=True, slope=m, intercept=b,
                max_error=max(abs(y-(m*x+b)) for x, y in rows))


def remainder(rows):
    """Check operator.mod (%) and np.remainder signs against truncation and divisor sign correction."""
    if any(b == 0 for a, b, y in rows):
        raise ValueError("Remainder requires nonzero divisors")
    raw_errors = []
    corrected_errors = []
    for i, (a, b, y) in enumerate(rows):
        raw = math.fmod(a, b)
        corrected = raw+b if raw and (raw < 0) != (b < 0) else raw
        if raw != y:
            raw_errors.append(i)
        if corrected != y:
            corrected_errors.append(i)
    return dict(raw_errors=len(raw_errors), sign_corrected_errors=len(corrected_errors),
                first_mismatch=rows[raw_errors[0]] if raw_errors else None)


def branches(rows):
    """Test np.where or conditional selection and report all matching condition,true,false columns."""
    matches = []
    for c, a, b in permutations(range(3)):
        if all((r[a] if r[c] else r[b]) == r[-1] for r in rows):
            matches.append([c, a, b])
    return dict(matching_orders=matches)


def sensitivity(rows):
    """Measure output spans when varying one input while holding all others fixed."""
    spans = []
    for i in range(len(rows[0])-1):
        groups = {}
        for r in rows:
            group = groups.setdefault(r[:i]+r[i+1:-1], {})
            if group.setdefault(r[i], r[-1]) != r[-1]:
                raise ValueError("Repeated inputs have conflicting outputs")
        ranges = []
        for group in groups.values():
            if len(group) > 1:
                ys = group.values()
                ranges.append(max(ys)-min(ys))
        spans.append(dict(groups=len(ranges), max_span=max(ranges, default=None)))
    return dict(by_input=spans)


METHODS = {difference: (1,), line: (1,), remainder: (2,), branches: (3,),
           sensitivity: (1, 2, 3)}


def menu(arity=None, *, grow=False):
    choices = {f.__name__: dict(inputs=sizes, purpose=f.__doc__)
            for f, sizes in METHODS.items() if arity is None or arity in sizes}
    if arity in (None, 1):
        for name, purpose in genome.TARGETS.items():
            ready = genome.path_for(name).is_file()
            if ready or grow:
                choices[name] = dict(inputs=(1,), purpose=purpose, saved=ready)
    return choices


def measure(rows, *, method=None, goal=None, ask=None, grow=False):
    """Choose one compatible function by name. Neither goal nor response supplies code."""
    import json
    if not isinstance(rows, (list, tuple)) or not 1 <= len(rows) <= 4096:
        raise ValueError("Expected 1 to 4096 rows")
    if any(not isinstance(r, (list, tuple)) or not 2 <= len(r) <= 4 or
           len(r) != len(rows[0]) or any(type(x) not in (int, float) or
           not -1e50 <= x <= 1e50 for x in r) for r in rows):
        raise ValueError("Use rectangular finite numeric rows with 2 to 4 columns and magnitude <= 1e50")
    data = [tuple(map(float, r)) for r in rows]
    choices = menu(len(data[0])-1, grow=grow)
    if method is None:
        if not ask or not goal:
            raise ValueError("Supply a method name or ask the hive with a goal")
        method = ask("Choose the method naming the requested operation if available. Otherwise match the goal. Last column is output. Reply only with its name.",
                     json.dumps(dict(goal=goal, methods=choices, sample=data[:5])), 12,
                     grammar="root ::= " + " | ".join(map(json.dumps, choices))).strip()
    if method in genome.TARGETS and len(data[0]) == 2:
        result = genome.evaluate(method, data, ask if grow else None)
        return dict(method=method, rows=len(data), result=result)
    if method not in choices:
        raise ValueError("Unknown or incompatible numerical method")
    fn = next(f for f in METHODS if f.__name__ == method)
    result = dict(method=method, rows=len(data), result=fn(data))
    json.dumps(result, allow_nan=False)
    return result
