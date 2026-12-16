"""Score every affected row, retaining signed deviations and endpoint controls."""
import argparse
import json
from math import fsum, prod

from .pascal_two import read, candidate
from .pascal_persistence import profile


def gap(rows):
    x, y = [profile(rows[k]) for k in ("none", "9-12")]
    return fsum(abs(a-b) for a, b in zip(x, y, strict=True))/2


def score(case, name):
    schedules = case["schedules"]
    rows = []
    for n in range(14, 33):
        a, b = [{k: v[n-12] for k, v in schedules[key]["arms"].items()}
                for key in ("reference", name)]
        delta = {"separation": gap(b)-gap(a)}
        for key in a:
            delta[key+"_mass"] = b[key]["gain"]/a[key]["gain"]-1
            delta[key+"_error"] = b[key]["error"]-a[key]["error"]
        limits = {"mass": .05, "error": .01, "separation": .002}
        misses = [k for k, v in delta.items() if abs(v) > limits[k.split("_")[-1]]]
        rows.append(dict(depth=n, delta=delta, misses=misses))
    if rows[-1]["delta"] != case["differences"] or set(rows[-1]["misses"]) != set(case["failures"]):
        raise ValueError("Endpoint mismatch")
    return rows


def linear(factors, reference):
    return [prod(factors[1:n])/prod(reference[1:n])-1
            for n in range(2, len(reference)+1)]


def summarize(case, rows):
    worst = {kind: max(((row["depth"], k, v) for row in rows
                        for k, v in row["delta"].items() if k.endswith(kind)),
                       key=lambda x: abs(x[2])) for kind in ("mass", "error", "separation")}
    print(case, sum(len(r["misses"]) for r in rows[:-1]), len(rows[-1]["misses"]),
          *(f"{d} {k} {v:.5%}" for d, k, v in worst.values()))


def run():
    ref = read("shared")["none"]["multipliers"]
    result = {}
    for split in ("known", "reserved", "reverse"):
        data = read("two_"+split)
        expected = linear(data["multipliers"], ref)
        scored = {}
        for key, case in data["cases"].items():
            rows = score(case, "reverse" if split == "reverse" else "two")
            summarize(split+" "+key, rows)
            scored[key] = rows
            if float(key) == 1/256:
                print("Weak max linear residual", max(abs(r["delta"][k+"_mass"]-e)
                      for r, e in zip(rows, expected, strict=True) for k in ("none", "9-12")))
        result[split] = dict(linear=expected, cases=scored)
    result["cuts"] = {k: max(map(abs, linear(candidate(ref, k), ref))) for k in range(1, 19)}
    print(result["cuts"])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run()
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data, file, indent=1, allow_nan=False)
