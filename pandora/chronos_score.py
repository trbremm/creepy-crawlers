"""Offline examiner for two chronological streams of [tick, channel]."""
from collections import defaultdict, deque


def score(truth, emitted, lag, slack=2):
    """Match earliest feasible emissions at one externally calibrated delay.

    Equal-width windows advance monotonically within each channel. Taking
    the earliest feasible tick leaves all later ticks for later windows,
    maximizing hits. Lag error describes this pairing, without a second
    optimization. Each broken boundary between adjacent matched input
    times counts once, regardless of enumeration within simultaneous sets.
    """
    if slack < 0:
        raise ValueError("slack must be nonnegative")
    queues = defaultdict(deque)
    for tick, channel in emitted:
        queues[channel].append(tick)

    groups = {}
    hits = error = 0
    for tick, channel in truth:
        target = tick + lag
        pending = queues[channel]
        while pending and pending[0] < target - slack:
            pending.popleft()
        if not pending or pending[0] > target + slack:
            continue
        observed = pending.popleft()
        hits += 1
        error += abs(observed - target)
        lo, hi = groups.get(tick, (observed, observed))
        groups[tick] = min(lo, observed), max(hi, observed)

    previous = None
    violations = 0
    for lo, hi in groups.values():
        if previous is not None and previous >= lo:
            violations += 1
        previous = hi

    expected = len(truth)
    total = expected + len(emitted)
    misses, extras = expected - hits, len(emitted) - hits
    return dict(expected=expected, hits=hits, misses=misses, extras=extras,
                exact=not (misses or extras or violations),
                orderErrors=violations, absLagError=error,
                f1=2 * hits / total if total else 1.0)
