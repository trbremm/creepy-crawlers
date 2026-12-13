"""Remove alternating signs by switching trial identity on odd lags at row 12."""
from math import fsum

from .check_pascal_tail import verify
from .pascal_director import replay
from .pascal_tail import main, one_relay, quiet_chain, read, analyze, SIGNS


def transport(runner, quiet, factors, incoming, expected, sign):
    # Each input is mirror symmetric. Reconstruct only the distinct sites.
    row = [[0.]*20+list(site) for site in zip(*incoming, strict=True)]
    for n in range(13, 33):
        pair = [[0.]*len(row[0]), *row]
        base = quiet[n-1]
        factor = factors[n-13] or 1.
        half = []
        for k in range(n//2+1):
            drive = [b+factor*(x+y)/2 for b,x,y in zip(base, pair[k], pair[k+1], strict=True)]
            out = replay(runner, drive)
            if out[:8+n] != quiet[n][:8+n]:
                raise ValueError("Premature signal")
            half.append([a-b for a,b in zip(out, quiet[n], strict=True)])
        row = half + half[:(n+1)//2][::-1]
        if max(abs(x[8+n]-y) for x,y in zip(row, expected[n-12][sign], strict=True)) > 1e-10:
            raise ValueError(f"Arrival mismatch at {n}")
    return list(map(list, zip(*row, strict=True)))[40:]


def late(stats):
    peak = max(range(96,257), key=stats["mass"].__getitem__)
    alternating = abs(fsum((-1)**t*stats["signed"][t] for t in range(96,257)))
    return peak, stats["mass"][peak], alternating


def experiment(window):
    if window != 384:
        raise ValueError("Use --window 384")
    runner = one_relay()
    quiet = quiet_chain(runner, 32, delay=8+window)
    factors = read("shared")["none"]["multipliers"]
    reference = read("natural384_")
    result = {}
    for key, case in read("delay")["runs"]["8"]["cases"].items():
        old = reference[key+"@8"]
        if quiet[32][40:] != old["quiet"]:
            raise ValueError("Quiet baseline mismatch")
        expected = case["schedules"]["reference"]["arms"]["none"]
        incoming = {s: [old["incoming"][SIGNS[i^(t%2)]][t] for t in range(window+1)]
                    for i,s in enumerate(SIGNS)}
        for a,b in zip(incoming["positive"],incoming["negative"],strict=True):
            if a != a[::-1] or b != b[::-1] or min(x-y for x,y in zip(a,b)) < -1e-12:
                raise ValueError("Unexpected sign or asymmetry")
        traces = {s: transport(runner, quiet, factors, incoming[s], expected, s) for s in SIGNS}
        stats = analyze(traces)
        item = dict(incoming=incoming, traces=traces, **stats)
        verify(item)
        result[key] = item
        print(key, late(old), late(stats), stats["peak"], max(stats["mass"]), stats["tail"], flush=True)
    return result


if __name__ == "__main__":
    main(experiment)
