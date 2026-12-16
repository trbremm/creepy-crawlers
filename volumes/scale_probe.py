"""First-arrival similarity across depth. Run python -S -m volumes.scale_probe."""
from math import exp, log
from statistics import linear_regression

from .power_probe import DEPTHS, chain


def run(sign):
    runner = chain()

    def arrival(x):
        runner.reset()
        out = {}
        for t in range(max(DEPTHS)+1):
            row = runner.step({"signal": sign*x if t == 0 else 0.})
            if t in DEPTHS:
                out[t] = row[f"d{t}"]
        return out

    quiet, unit = arrival(0), arrival(1)

    def response(d, x):
        return (arrival(x)[d]-quiet[d])/(unit[d]-quiet[d])

    knees, shapes = {}, {}
    for d in DEPTHS:
        lo, hi = 0., 1.
        for _ in range(25):
            mid = (lo+hi)/2
            if response(d, mid) < .5:
                lo = mid
            else:
                hi = mid
        knees[d] = (lo+hi)/2
        shapes[d] = [response(d, k*knees[d]) for k in (.25, .5, 2.)]

    def predict(transform):
        slope, offset = linear_regression([transform(d) for d in DEPTHS[:3]],
                                          [log(knees[d]) for d in DEPTHS[:3]])
        print("log slope", round(slope, 4))
        return lambda d: exp(offset + slope*transform(d))

    power, compound = predict(log), predict(float)
    print("sign depth measured power compound shape_gap adjacent_gap")
    for d in DEPTHS:
        gap = max(abs(x-y) for x, y in zip(shapes[1], shapes[d]))
        adjacent = max(abs(x-y) for x, y in zip(shapes[max(1, d//2)], shapes[d]))
        print(sign, d, *(f"{v:.6f}" for v in (knees[d], power(d), compound(d), gap, adjacent)))


if __name__ == "__main__":
    run(1)
    run(-1)

