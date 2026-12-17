"""Delayed paired recall on the aligned torus. All state changes use cells."""
import json
from itertools import permutations
import numpy as np
from .highlife_address import board, step


def advance(cells, ticks):
    for _ in range(ticks):
        cells = step(cells)
    return cells


def unique(cells):
    states, index = np.unique(cells, axis=0, return_inverse=True)
    return states, index.reshape(-1)


def measure():
    pairs = list(permutations(range(1, 16), 2))
    cues = np.stack([board([0, 0, c]) for c in range(16)])
    writes = np.stack([board([a, b, 0]) for a, b in pairs])
    mask = board([15, 15, 0]).astype(bool)
    site = board([15, 0, 0]).astype(bool)
    labels = {board([b, 0, 0])[site].tobytes(): b for b in range(16)}

    def store(inputs):
        after = advance(inputs, 96)
        after[:, mask] = 0
        traces, index = unique(after)
        return advance(traces, 192)[index]

    def probe(states):
        trials = np.maximum(states[:, None], cues[None]).reshape(-1, 48, 48)
        result = advance(trials, 96)
        return np.array([labels.get(r.tobytes(), -1) for r in result[:, site]]).reshape(-1, 16)

    memory = store(writes)
    states, index = unique(memory)
    # Check that the entire cell grid is in the two slots replaced on write.
    # This proves the next physical input is identical for every prior history.
    if memory[:, ~mask].any():
        raise ValueError("residual outside write region: cannot factor second write")
    answers = probe(states)[index]
    blank = probe(np.zeros_like(states[:1]))[0]
    a, b = np.array(pairs).T
    same_mass = np.array([[c != x and c.bit_count() == x.bit_count()
                           for c in range(16)] for x in a.tolist()])
    hits = answers == b[:, None]
    # Row i is the old pair, column j the replacement. Exclude identical writes.
    retained = answers[:, a].T == b[:, None]
    changed = ~np.eye(len(pairs), dtype=bool)
    same_trace = index[:, None] == index[None, :]
    def score(arr):
        return [int(arr.sum()), arr.size]
    novel = (np.arange(16) != 0) & (np.arange(16) != a[:, None]) & (np.arange(16) != b[:, None])
    expected = np.stack([board([x ^ y, x ^ y, 0]) for x, y in pairs])
    return dict(delay_exact=score((memory == expected).all(axis=(1, 2))),
                rule_matches=score(answers == ((a ^ b)[:, None] ^ np.arange(16))),
                novel_nonempty=score(answers[novel] > 0),
                states=len(states), histories_per_state=np.bincount(index).tolist(),
                recall=score(hits[np.arange(len(a)), a]),
                silence=score(hits[:, 0]), equal_mass_wrong=score(hits[same_mass]),
                wrong=score(hits[np.arange(16) != a[:, None]]),
                cut=score(blank[a] == b), invalid=int((answers < 0).sum()),
                distinct_returns_per_cue=[len(set(answers[a == c, c])) for c in range(1, 16)],
                old_same_trace=score(retained[changed & same_trace]),
                old_new_trace=score(retained[~same_trace]),
                old_rebound=score(retained[changed & (a[:, None] == a[None, :])]),
                examples=[dict(pair=p, trace=int(index[i]), probes=answers[i].tolist())
                          for i, p in enumerate(pairs) if p in [(1, 2), (1, 4), (4, 7)]])


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
