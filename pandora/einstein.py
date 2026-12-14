"""Adaptive first-page selection for Pandora's local catalog."""
from collections import defaultdict
from math import asinh, sin, sinh


def separation(angle, k):
    """Distance at unit radius on a surface of curvature -k squared."""
    half_chord = sin(angle / 2)
    return 2 * asinh(sinh(k) * half_chord) / k if k else 2 * half_chord


def spread(hits, size=8, *, flat=False):
    """Open one independent fan per directory, then relax crowding in place."""
    groups = defaultdict(list)
    for i, entry in enumerate(hits):
        groups[entry.path.rpartition("/")[0]].append(i)
    angles = {}
    for folder, indices in groups.items():
        step = .7 / max(1, len(indices) - 1)
        for pos, i in enumerate(sorted(indices, key=lambda j: hits[j].name)):
            angles[i] = folder, pos * step

    target = min(size, len(hits))
    selected = set()
    beams = defaultdict(list)
    k = 0.0
    while len(selected) < target:
        for i in range(len(hits)):
            if i in selected:
                continue
            folder, angle = angles[i]
            if all(separation(abs(angle - other), k) >= .8 for other in beams[folder]):
                selected.add(i)
                beams[folder].append(angle)
                if len(selected) == target:
                    break
        if flat or len(selected) == target:
            break
        k += .25
    front = [hits[i] for i in sorted(selected)]
    tail = [e for i, e in enumerate(hits) if i not in selected]
    return front + tail, dict(k=k, admitted=len(front), folders=len(beams))
