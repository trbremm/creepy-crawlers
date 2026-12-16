"""Offline connectivity experiments for Pandora."""
import json
from collections import deque
from pathlib import Path
import subprocess

from mendel import voice


def distances(edges, source, split=False):
    """Minimum hops along reciprocal contacts, ignoring edge strengths."""
    neighbors = {}
    for a, b, _, middle in edges:
        if split and middle:
            continue
        neighbors.setdefault(a, []).append(b)
        neighbors.setdefault(b, []).append(a)
    hops = {source: 0}
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for other in neighbors.get(node, ()):
            if other not in hops:
                hops[other] = hops[node] + 1
                queue.append(other)
    return hops


def probe(founder, channel):
    if type(channel) is not int or channel not in range(8):
        raise ValueError("Expected a channel from 0 to 7")
    organ = voice.grow(voice.write(founder))["voice"]
    source = organ["inputs"][channel]
    runs = json.loads(subprocess.run(
        ["node", str(Path(__file__).with_name("probe.mjs"))],
        input=json.dumps(dict(organ=organ, channel=channel)), text=True,
        capture_output=True, check=True).stdout)
    for name, taps in runs.items():
        hops = distances(organ["edges"], source, name == "split")
        for tap, (a, b, *bonds) in zip(taps, organ["ports"], strict=True):
            tap.update(sites=[a, b], bonds=bonds, hops=[hops.get(a), hops.get(b)])
    return dict(founder=founder, channel=channel, source=source,
                ticks=10, threshold=1e-12, runs=runs)
