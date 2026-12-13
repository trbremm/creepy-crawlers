"""Offline observer for already examined Pascal trial swaps."""
import argparse
import json
from math import fsum, sqrt

from .pascal_phase import read, late, SIGNS


def project(series, first, stop):
    x = series[first:stop]
    if not x or len(x)%2:
        raise ValueError("Complete pairs required")
    pairs = list(zip(x[::2], x[1::2], strict=True))
    sums = [(a+b)/sqrt(2) for a,b in pairs]
    diffs = [(-1)**first*(a-b)/sqrt(2) for a,b in pairs]
    energy = fsum(v*v for v in x)
    if abs(fsum(v*v for v in sums+diffs)-energy) > 1e-12*energy:
        raise ValueError("Lost projection energy")
    direct = fsum((-1)**i*series[i] for i in range(first,stop))
    if abs(sqrt(2)*fsum(diffs)-direct) > 1e-12:
        raise ValueError("Pair sign or window misaligned")
    return dict(difference=fsum(v*v for v in diffs)/energy,
                parity=abs(direct)/fsum(map(abs,x)), signed=direct, energy=energy)


def run():
    windows = [(96,104),(95,103),(64,104)]
    for a,b in windows:
        for mode in (0,1):
            control = project([(-1)**(mode*i) for i in range(104)],a,b)
            if abs(control["difference"]-mode)>1e-12 or control["signed"]!=mode*(b-a):
                raise ValueError("Control failure")
    source, swapped = read("natural384_"),read("phase")
    early, tails = read("duration"),read("suffix")
    results = {}
    for key, variants in early.items():
        old = source[key+"@8"]
        result = {}
        for name,item in {"natural":old,"swapped":swapped[key],**variants,**tails[key]}.items():
            kept = set(item.get("keep", []))
            history = item.get("incoming")
            signal = []
            for t in range(385):
                inp = history or (old if t in kept else swapped[key])["incoming"]
                p,m = [inp[s][t] for s in SIGNS]
                signal.append(fsum(x-y for x,y in zip(p,m,strict=True))/2)
            target = late(item)[1]/late(old)[1]
            result[name] = dict(ratio=target, target=target>.1,
                                windows={str(a):project(signal,a,b) for a,b in windows})
        results[key] = result
        for a,b in windows:
            ws = [v["windows"][str(a)] for v in result.values()]
            if len(set(w["energy"] for w in ws))!=1:
                raise ValueError("Magnitude mismatch")
            for metric in ("difference","parity"):
                misses = [n for n,v in result.items()
                          if (v["windows"][str(a)][metric]>.5)!=v["target"]]
                print(key,a,metric,misses)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run()
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data,file,indent=1,allow_nan=False)
