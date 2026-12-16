"""Growth with a second sense: a point also feels how much it is listened to.

The echo of volumes/chorus_grow.py is diag(J^n): a point's own closed walks. A link
a point only sends on adds nothing to it, so a rule built on the echo alone can only
grow reciprocity, which is loops. Here each point gains one more local reading:

    heard[i] = sum of |w| over every open link whose source is i

which lives entirely on i's own sending side and needs no other point's state. With
it a point can choose where to grow (towards whoever is least listened to) and which
link to close (a reciprocal one before a one-way one), which is how a valve is made:
i keeps reading j while j stops reading i.

Nothing outside the volume reads or decides. The readers only score, afterwards.
"""
import numpy as np

from . import chorus as vol
from . import chorus_grow as grow
from . import chorus_loops as loops


def heard(board):
    """How much each point is listened to: the open weight leaving it."""
    n = len(board["candidates"])
    out = np.zeros(n)
    src = board["candidates"][board["open"]]
    np.add.at(out, src, np.abs(board["weights"][board["open"]]))
    return out


def reads(board):
    """reads[i, k] is True when candidate k of point i also reads point i back."""
    cand, open_ = board["candidates"], board["open"]
    n, k = cand.shape
    table = np.zeros((n, n), dtype=bool)
    rows = np.repeat(np.arange(n), k)
    table[rows[open_.ravel()], cand.ravel()[open_.ravel()]] = True
    return table[cand, np.arange(n)[:, None]]


def polarity(board, back):
    """Do the one-way links point the same way? The mean unit step of a one-way link.

    A valve i <- j carries j's state into i, so its direction in space is xyz[i] - xyz[j].
    The mean of those unit steps is zero when valves point every which way, and reaches
    one when the volume has an axis. Nothing uses it: it is only a reading for us.
    """
    pick = board["open"] & ~back
    if not pick.any():
        return dict(polarity=0.0, axis=[0.0, 0.0, 0.0])
    rows = np.repeat(np.arange(len(board["candidates"])), board["candidates"].shape[1])
    step = board["xyz"][rows[pick.ravel()]] - board["xyz"][board["candidates"].ravel()[pick.ravel()]]
    unit = step / (np.linalg.norm(step, axis=1, keepdims=True) + 1e-12)
    mean = unit.mean(0)
    return dict(polarity=float(np.linalg.norm(mean)), axis=[float(v) for v in mean])


def counts(board):
    """One-way and reciprocal open links, the short loops, and the valves' axis."""
    back = reads(board)
    open_ = board["open"]
    recip = int((open_ & back).sum())
    total = int(open_.sum())
    J = loops.dense(grow.as_volume(board))
    J2, J3 = J @ J, J @ J @ J
    return dict(links=total, reciprocal=recip, oneway=total - recip,
                oneway_share=float((total - recip) / max(total, 1)),
                walk2=float(np.trace(J2)), walk3=float(np.trace(J3)),
                defect=loops.factorization(J, loops.halves(grow.as_volume(board)), 6)["defect"],
                **polarity(board, back))


def episode(board, seed, mode):
    """One babble, then every point's own move. mode "directed" uses the second sense."""
    rule = board["rule"]
    echo = grow.babble(board, seed, rule["babble"], rule["loudness"], rule["lags"])
    strength = np.abs(echo).sum(0)
    low, high = rule["target"]
    rng = np.random.default_rng([board["card"]["seed"], seed, 43])
    free = ~board["open"]
    weak, loud = strength < low, strength > high
    if mode == "random":
        order = rng.permutation(len(strength))
        want_grow, want_prune = int(weak.sum()), int(loud.sum())
        weak = np.zeros_like(weak); loud = np.zeros_like(loud)
        weak[order[:want_grow]] = True
        if want_prune:
            loud[order[len(order) - want_prune:]] = True
    listened = heard(board)
    back = reads(board) if mode == "directed" else None
    grew = pruned = valves = 0
    for i in np.nonzero(weak & free.any(1))[0]:
        if mode == "directed":                 # grow towards the least listened-to candidate
            pick = np.where(free[i], listened[board["candidates"][i]], np.inf).argmin()
        elif mode == "random":
            spare = np.nonzero(free[i])[0]
            pick = spare[rng.integers(len(spare))]
        else:
            pick = int(np.argmax(free[i]))     # the nearest candidate not yet open
        board["open"][i, pick] = True
        grew += 1
    for i in np.nonzero(loud)[0]:
        if board["open"][i].sum() <= 1:
            continue
        cost = np.where(board["open"][i], np.abs(board["weights"][i]), np.inf)
        if mode == "directed":                 # among the weakest, cut a loop before a valve
            cost = cost + np.where(board["open"][i] & ~back[i], rule["keep_oneway"], 0.0)
            if board["open"][i, int(np.argmin(cost))] and back[i, int(np.argmin(cost))]:
                valves += 1
        board["open"][i, int(np.argmin(cost))] = False
        pruned += 1
    return dict(grew=grew, pruned=pruned, valves_made=valves,
                echo_mean=float(strength.mean()), heard_mean=float(listened.mean()),
                **counts(board))


def develop(board, mode):
    if mode == "none":
        return []
    return [episode(board, 200 + e, mode) for e in range(board["rule"]["episodes"])]


def two_stream_score(board, ticks, gain=None):
    """Each half hears its own bits: what each half knows of its own and the other's."""
    run = grow.as_volume(board)
    g = gain if gain is not None else board["rule"]["gain"]
    train = loops.two_streams(run, 1, ticks, g)
    test = loops.two_streams(run, 2, ticks, g)
    return loops.crosstalk(train, test)
