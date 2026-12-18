"""Challenge failure rules with recovering combinations. No tool dispatch."""
from .cognition import effect


def order(mask):
    return mask.bit_count(), mask


def project(rows, size):
    """Minimum coordinates preserving measured differences. Refuse unstable inputs."""
    if size < 2 or size > 32 or size & (size-1):
        raise ValueError("Expected one to five binary changes")
    for x, y in rows.items():
        if type(x) is not int or not 0 <= x < size or type(y) is not bool:
            raise ValueError("Expected Boolean evidence at a valid address")
    for key in sorted(range(size), key=order):
        table = {}
        for x, y in rows.items():
            if table.setdefault(key & x, y) != y:
                break
        else:
            return dict(key=key, table=[[x, table[x]] for x in sorted(table)],
                        forecast=[table.get(x & key) for x in range(size)])
    raise ValueError("No consistent projection")


def remember(rows, x, y):
    if type(y) is not bool or (x in rows and rows[x] != y):
        raise ValueError("Unstable observation. Recheck the supplier.")
    rows[x] = y


def reopen(study, probe, *, stress_ignored=True):
    """Probe missing states of the current explanation, then stress ignored bits."""
    size = len(study["forecast"])
    rows = {}
    for pair in study["history"]:
        remember(rows, pair["input"], pair["observed"])
    steps = []
    while True:
        model = project(rows, size)
        key = model["key"]
        missing = [x for x in range(size) if x & key == x and x not in rows]
        # Toggle the ignored coordinates together. A contradiction forces refinement.
        stress = [x for x in range(size) if x | key == size-1 and x not in rows]
        if not missing and (not stress or not stress_ignored):
            break
        x = min(missing or stress, key=order)
        before = model["forecast"][x]
        y = probe(x)
        remember(rows, x, y)
        steps.append(dict(input=x, key=key, predicted=before, observed=y,
                          old=effect(study["rule"], x)))
    return dict(model=model, steps=steps, evidence=[[x,y] for x,y in sorted(rows.items())],
                unseen=[x for x in range(size) if x not in rows])


def repair(forecast, mask):
    """Never edit an already working input. Unknown outcomes are not recoveries."""
    if type(mask) is not int or not 0 <= mask < len(forecast):
        raise ValueError("Mask outside the experiment")
    if forecast[mask] is None:
        return None
    return min((x for x in range(mask+1) if x & mask == x and forecast[mask ^ x] is True),
               key=order, default=None)


def audit(prediction, truth):
    if len(prediction) != len(truth) or any(type(x) is not bool for x in truth):
        raise ValueError("Incomplete audit")
    rows = []
    for x, worked in enumerate(truth):
        edit = repair(prediction, x)
        best = repair(truth, x)
        restored = edit is not None and truth[x ^ edit]
        rows.append(dict(input=x, edit=edit, unnecessary=worked and bool(edit),
                         failed=not worked and not restored,
                         minimal=restored and order(edit)[0] == order(best)[0]))
    return dict(unnecessary=sum(r["unnecessary"] for r in rows),
                failed=sum(r["failed"] for r in rows),
                minimal=sum(r["minimal"] for r in rows),
                exceptions=[r for r in rows if not r["minimal"]])
