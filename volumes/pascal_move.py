"""Move a fixed eight-tick row 12 excursion along a shared quiet history."""
import argparse
import json

from .pascal_phase import SIGNS, one_relay, quiet_chain, read, analyze, late, transport, verify


def run(starts=(64,80), *, center=False, reverse=False, swap=False):
    runner = one_relay()
    quiet = quiet_chain(runner, 32, delay=392)
    factors = read("shared")["none"]["multipliers"]
    reference = read("natural384_")
    expected = [{sign: [0.]*(d+1) for sign in SIGNS} for d in range(12,33)]
    result = {}
    for key in ("0.03125", "0.375"):
        old = reference[key+"@8"]
        if old["quiet"] != quiet[32][40:]:
            raise ValueError("Quiet history mismatch")
        template = {s: old["incoming"][s][80:88] for s in SIGNS}
        if swap:
            pos, neg = [template[s] for s in SIGNS]
            template = {s: [] for s in SIGNS}
            for t in range(8):
                for s in SIGNS:
                    template[s].append([])
                pair = zip(pos[t], neg[t], pos[t^1], neg[t^1], strict=True)
                for a,b,c,d in pair:
                    mean, diff = (c+d)/2, (a-b)/2
                    u, v = mean+diff, mean-diff
                    if abs((u+v)-(c+d)) > 1e-14 or abs((u-v)-(a-b)) > 1e-14:
                        raise ValueError("Adjacent offset exchange failed")
                    template["positive"][t].append(u)
                    template["negative"][t].append(v)
        if reverse:
            pos, neg = [template[s] for s in SIGNS]
            template = {s: [[-v for v in row] for row in other]
                        for s,other in zip(SIGNS,(neg,pos))}
            for x,y,p,q in zip(pos,neg,template["positive"],template["negative"],strict=True):
                if any(u+v != -(a+b) or u-v != a-b for a,b,u,v in zip(x,y,p,q,strict=True)):
                    raise ValueError("Mean reversal changed the paired signal")
        if center:
            pos, neg = [template[s] for s in SIGNS]
            template = {s: [[m*(a-b)/2 for a,b in zip(x,y,strict=True)]
                            for x,y in zip(pos,neg,strict=True)]
                        for s,m in zip(SIGNS,(1,-1))}
            for x,y,p,q in zip(pos,neg,template["positive"],template["negative"],strict=True):
                if any(u+v or u-v != a-b for a,b,u,v in zip(x,y,p,q,strict=True)):
                    raise ValueError("Centering changed the paired signal")
        result[key] = {}
        for start in starts:
            traces = {}
            for sign in SIGNS:
                incoming = [[0.]*13 for _ in range(385)]
                incoming[start:start+8] = template[sign]
                out = transport(runner, quiet, factors, incoming, expected, sign)
                if any(any(row) for row in out[:start]):
                    raise ValueError("Nonzero before burst")
                traces[sign] = out
            item = dict(traces=traces, **analyze(traces))
            verify(item)
            t = max(range(start,start+257), key=item["mass"].__getitem__)
            item.update(relative_lag=t-start, relative_peak=item["mass"][t])
            result[key][str(start)] = item
            print(key, start, t-start, item["mass"][t], late(item), item["peak"], item["tail"], flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--adjacent", action="store_true")
    mode.add_argument("--center", action="store_true")
    mode.add_argument("--reverse-mean", action="store_true")
    mode.add_argument("--swap-mean", action="store_true")
    args = parser.parse_args()
    if args.center or args.reverse_mean or args.swap_mean:
        data = run((79,80,81), center=args.center, reverse=args.reverse_mean, swap=args.swap_mean)
    else:
        data = run((78,79,81,82)) if args.adjacent else run()
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data,file,indent=1,allow_nan=False)
