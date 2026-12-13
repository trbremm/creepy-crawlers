"""Send a one-tick root pulse through the entire triangle, retaining all later input."""
from .pascal_director import replay
from .pascal_tail import main, read, analyze, quiet_chain, one_relay


def propagate(runner, quiet, factors, pulse, delay, expected, sign):
    row = [[0.]*delay+[pulse]+[0.]*(len(quiet[0])-delay-1)]
    for depth in range(1, 33):
        base = quiet[depth-1]
        pair = [base, *row, base]
        factor = factors[depth-13] if depth >= 14 else 1.
        half = []
        for k in range(depth//2+1):
            drive = [b+factor*((x-b)+(y-b))/2
                     for b, x, y in zip(base, pair[k], pair[k+1], strict=True)]
            half.append(replay(runner, drive))
        row = half + half[:(depth+1)//2][::-1]
        start = delay+depth
        if any(trace[:start] != quiet[depth][:start] for trace in row):
            raise ValueError("Nonzero before arriving")
        if depth >= 12:
            arrival = [trace[start]-quiet[depth][start] for trace in row]
            if max(abs(x-y) for x, y in zip(arrival, expected[depth-12][sign], strict=True)) > 1e-10:
                raise ValueError(f"Mismatch at {depth}")
        if depth == 12:
            incoming = [[x[t]-quiet[12][t] for x in row] for t in range(start, len(quiet[12]))]
    return incoming, [[x[t]-quiet[32][t] for x in row] for t in range(start, len(quiet[32]))]


def run(window, schedule="reference"):
    runner = one_relay()
    saved = read("delay")
    factors = {"reference": read("shared")["none"]["multipliers"],
               "switch": saved["multipliers"]}[schedule]
    source = saved["runs"]
    result = {}
    for delay in (0, 8):
        quiet = quiet_chain(runner, 32, delay=delay+window)
        for key, case in source[str(delay)]["cases"].items():
            expected = case["schedules"][schedule]["arms"]["none"]
            incoming, traces = {}, {}
            for sign, mult in (("positive", 1), ("negative", -1)):
                incoming[sign], traces[sign] = propagate(
                    runner, quiet, factors, mult*float(key), delay, expected, sign)
            stats = analyze(traces)
            peak = stats["peak"]
            print(key, delay, stats["mass"][0], peak, stats["mass"][peak],
                  stats["signed"][peak], stats["tail"], flush=True)
            result[f"{key}@{delay}"] = dict(incoming=incoming, traces=traces,
                                           quiet=quiet[32][-window-1:], **stats)
    return result


if __name__ == "__main__":
    main(run)
