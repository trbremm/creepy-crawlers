"""Board #809. Observe completed active networks without changing development."""
from collections import Counter, deque
from unittest.mock import patch

import torch

from . import outward_buds as assay


def measure(edges, founders):
    """Breadth-first search from every founder node, ignoring edge order."""
    graph = {}
    for u, v in edges:
        graph.setdefault(u, set()).add(v)
        graph.setdefault(v, set()).add(u)
    hops = dict.fromkeys(founders, 0)
    queue = deque(hops)
    while queue:
        node = queue.popleft()
        for other in graph.get(node, ()):
            if other not in hops:
                hops[other] = hops[node] + 1
                queue.append(other)
    assert graph.keys() <= hops.keys()
    return Counter(d for d in hops.values() if d)


def audit(seed):
    # Retain the actual instance to inspect its endpoints after all cold probes.
    instances = []

    def observe(*args, **kwargs):
        instances.append(original(*args, **kwargs))
        return instances[-1]

    original = assay.Twins
    with patch.object(assay, "Twins", observe):
        rows = assay.run(seed)
    h, = instances
    totals = {arm: Counter() for arm in assay.ARMS}
    for r in range(h.B):
        arm = assay.ARMS[r % 4]
        row = rows[r // 4][arm]
        edges = h.end[r].tolist()
        active = h.active[r].bool().tolist()
        founders = {v for pair in edges[:h.n] for v in pair}
        assert founders and founders <= set(range(48))
        if r == 0:
            print(seed, "unused founder slots", sorted(set(range(48)) - founders))
        assert all(v in founders or v >= 48 for pair in edges[h.n:] if pair != [0, 0] for v in pair)
        final = [pair for pair, on in zip(edges, active) if on]
        distances = measure(final, founders)
        sites = row["sites"]
        assert sum(distances.values()) == len(sites)
        assert len(final) == h.n + 2 * len(sites)
        # Identify new springs by their endpoints, independently of slot number.
        recursive = sum(any(v not in founders for v in edges[s]) for s in sites)
        assert recursive == row["recursive"]
        assert sum(distances.values()) - distances[1] == row["outer"]
        assert max(distances, default=0) == row["radius"]
        totals[arm].update(births=len(sites), recursive=recursive)
        totals[arm].update(distances)
    for arm, counts in totals.items():
        print(seed, arm, dict(counts))


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in (4050, 4051, 4052):
        audit(seed)
