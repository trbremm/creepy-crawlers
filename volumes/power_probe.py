"""Run python -B -S -m volumes.power_probe for the fixed relay depth sweep."""
from math import exp, log, sqrt
from statistics import linear_regression

from .field_board import compile_board
from .portable import FieldRunner
from .tensor_ir import original

DEPTHS = (1, 2, 4, 8, 16)
XS = [2 ** (i / 2) for i in range(-14, 1)]


def chain():
    spec = original("relay")
    root = spec["modules"]["wire"]
    root["nodes"], root["outputs"] = {}, {}
    src = "@signal"
    for d in range(1, max(DEPTHS)+1):
        root["nodes"][f"r{d}"] = dict(op="shelf_relay", inputs=[src])
        src = f"r{d}.out"
        if d in DEPTHS:
            root["outputs"][f"d{d}"] = dict(type="dip64", source=src)
    return FieldRunner(compile_board(spec))


def sweep():
    runner = chain()

    def trace(x):
        runner.reset()
        return [runner.step({"signal": x if t == 0 else 0.}) for t in range(96)]

    quiet = trace(0)
    for sign in (1, -1):
        traces = [trace(sign*x) for x in XS]
        for d in DEPTHS:
            key = f"d{d}"
            curves = [[abs(a[key]-b[key]) for a, b in zip(rows, quiet)] for rows in traces]
            peaks = list(map(max, curves))
            assert all(max(c[:48]) == max(c) for c in curves), "Extend observation window"
            yield sign, d, peaks


def fit(y):
    # Minimize squared log error for both families. For fixed B the
    # optimal log A is the mean log residual before applying the scale.
    train = list(zip(XS[::2], y[::2]))
    p, intercept = linear_regression([log(x) for x, _ in train], [log(v) for _, v in train])

    def saturation(b):
        offsets = [log(v/x) + .5*log(1+b*x*x) for x, v in train]
        mean = sum(offsets)/len(offsets)
        return sum((v-mean)**2 for v in offsets), exp(mean)

    b = min([0.] + [2**(k/32) for k in range(-512, 1025)], key=lambda k: saturation(k)[0])
    a = saturation(b)[1]

    def error(fn):
        return 100*max(abs(fn(x)/v-1) for x, v in zip(XS[1::2], y[1::2]))

    return p, error(lambda x: exp(intercept)*x**p), error(lambda x: a*x/sqrt(1+b*x*x))


if __name__ == "__main__":
    print("sign depth  slope_low slope_high power_p  power_err% sat_err%")
    for sign, depth, y in sweep():
        low, high = (log(y[i+2]/y[i], 2) for i in (0, len(y)-3))
        print(f"{sign:+} {depth:7}", *(f"{v:9.3f}" for v in (low, high, *fit(y))))
