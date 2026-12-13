"""Apply frozen local and shifted observers to new row 12 burst positions."""
import argparse
import json
from math import fsum

from .pascal_duration import run, read, SIGNS
from .pascal_stagger import project


def observe(results):
    reference, swapped = read("natural384_"), read("phase")
    for k, cases in results.items():
        old = reference[k+"@8"]
        for name, item in cases.items():
            start = item["keep"][0]
            signal = []
            for t in range(385):
                rows = old if t in item["keep"] else swapped[k]
                p, m = [rows["incoming"][s][t] for s in SIGNS]
                signal.append(fsum(x-y for x,y in zip(p,m,strict=True))/2)
            windows = {str(i): project(signal, start+i, start+i+8) for i in (0,-1)}
            peak = max(range(max(start+1,96),257),key=item["mass"].__getitem__)
            item.update(windows=windows, after=peak,
                        after_ratio=item["mass"][peak]/max(old["mass"][96:257]))
            print(k, name, item["retained"], peak, item["after_ratio"],
                  [(v["difference"],v["parity"]) for v in windows.values()])


def experiment(starts):
    results = run({str(t):range(t,t+8) for t in starts})
    observe(results)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = experiment((64,80,112))
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data,file,indent=1,allow_nan=False)
