"""Growth driven by a point's own echo, measured by the volume itself.

An episode: the world is quiet and every point babbles with its own independent noise.
Each point keeps a running correlation of its state with its own state a few ticks back.
That is its echo: the weight of its own closed walks of that length. Then, locally:

  echo too weak  -> open one more of its own candidate links
  echo too loud  -> close its weakest open link

Nothing outside chooses. The control arm makes the same number of moves at random.
Scoring happens afterwards, with the readers of volumes/chorus.py, which never act.
"""
import numpy as np

from . import chorus as vol


def links(board):
    """The open links as the (idx, w) pair the chorus volume runs on."""
    idx = board["candidates"]
    w = np.where(board["open"], board["weights"], 0.0)
    return idx, w


def as_volume(board):
    """A board the chorus runner accepts, with this board's current links."""
    idx, w = links(board)
    out = dict(board)
    out["idx"], out["w"] = idx, w
    return out


def babble(board, seed, ticks, loudness, lags):
    """Quiet world, every point its own noise. Returns each point's echo per lag."""
    idx, w = links(board)
    n, gain = len(idx), board["rule"]["gain"]
    rng = np.random.default_rng([board["card"]["seed"], seed, 31])
    x = np.zeros(n)
    hold = np.zeros((max(lags) + 1, n))
    total = np.zeros((len(lags), n))
    mean = np.zeros(n)
    sq = np.zeros(n)
    for t in range(ticks):
        x = np.tanh(gain * (w * x[idx]).sum(1) + board["bias"] + loudness * rng.standard_normal(n))
        hold = np.roll(hold, 1, axis=0)
        hold[0] = x
        if t > max(lags):
            mean += x
            sq += x * x
            for i, lag in enumerate(lags):
                total[i] += x * hold[lag]
    count = ticks - max(lags)
    mean /= count
    var = sq / count - mean * mean + 1e-9
    return (total / count - mean * mean) / var


def episode(board, seed, mode):
    """One babble, then every point's own move. Returns how many points grew and pruned."""
    rule = board["rule"]
    lags = rule["lags"]
    echo = babble(board, seed, rule["babble"], rule["loudness"], lags)
    strength = np.abs(echo).sum(0)
    low, high = rule["target"]
    rng = np.random.default_rng([board["card"]["seed"], seed, 41])
    free = ~board["open"]
    weak = strength < low
    loud = strength > high
    if mode == "random":                      # the same numbers of moves, on random points
        want_grow, want_prune = int(weak.sum()), int(loud.sum())
        order = rng.permutation(len(strength))
        weak = np.zeros_like(weak)
        loud = np.zeros_like(loud)
        weak[order[:want_grow]] = True
        loud[order[len(order) - want_prune:]] = want_prune > 0
    grew = pruned = 0
    for i in np.nonzero(weak & free.any(1))[0]:
        board["open"][i, np.argmax(free[i])] = True       # the nearest candidate not yet open
        grew += 1
    for i in np.nonzero(loud)[0]:
        if board["open"][i].sum() > 1:
            w = np.where(board["open"][i], np.abs(board["weights"][i]), np.inf)
            board["open"][i, np.argmin(w)] = False
            pruned += 1
    return dict(grew=grew, pruned=pruned, echo_mean=float(strength.mean()),
                echo_low=float((strength < low).mean()), echo_high=float((strength > high).mean()),
                open=int(board["open"].sum()))


def develop(board, mode):
    """Run every growth episode. mode "echo" uses the rule, "random" is the control,
    "none" leaves the starting links alone."""
    history = []
    if mode != "none":
        for e in range(board["rule"]["episodes"]):
            history.append(episode(board, 100 + e, mode))
    return history


def score(board, ticks=9000, gain=None):
    """What a fresh-stream reader can recover from the grown volume (volumes/chorus.py)."""
    run = as_volume(board)
    g = gain if gain is not None else board["rule"]["gain"]
    train = vol.run(run, "fixed", 1, ticks, gain=g, twin=False)
    test = vol.run(run, "fixed", 2, ticks, gain=g)
    windows = vol.capacities(train, test, ticks)
    return dict(windows=windows, curve=vol.memory_curve(train, test, ticks),
                lyap_quiet=windows["quiet_late"]["lyap"], lyap_loud=windows["loud_late"]["lyap"],
                links=int(board["open"].sum()))
