"""Fixed panel. No pages, art or titles enter the brain."""
from volumes import artifacts, strip


def first(value):
    return value[0] if isinstance(value, list) else value


def panel():
    for path in sorted(strip.OUT.glob("*_s1.d1.replay.json"))[:20]:
        source = artifacts.read(path)
        case = next(c for c in source["cases"] if c["name"] == "pulse")
        part = source["part"]
        ticks = case["ticks"]
        key = next(iter(ticks[0]["outputs"]))
        if key != "out":
            part["out"] = int(key[1:])
        board = artifacts.strip_unit(strip.load(part))
        rows = [t["inputs"] for t in ticks]
        pulse = rows[0]["x0"]
        assert first(pulse) != 0
        changed = [dict(rows[0], x0=[0., 0.] if isinstance(pulse, list) else 0.), *rows[1:]]
        def trace(inputs):
            runner = artifacts.field_runner(board)
            return [first(runner.step(row)["out"]) for row in inputs]
        a, b = trace(rows), trace(changed)
        error = max(abs(first(t["outputs"][key])-v) for t, v in zip(ticks, a, strict=True))
        if error > artifacts.TOLERANCE:
            raise ValueError((path, error))
        lo, hi = min(a+b), max(a+b)
        def sense(v):
            return round(3*(v-lo)/(hi-lo)) if hi > lo else 0
        yield dict(id=part["id"], port=key, pulse=pulse, error=error,
                   original=a, omitted=b, bins=[[sense(x), sense(y)] for x,y in zip(a,b)])


if __name__ == "__main__":
    for r in panel():
        print(r["id"], sum(x!=y for x,y in r["bins"]), max(abs(x-y) for x,y in zip(r["original"],r["omitted"])))
