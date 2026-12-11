"""Replay spatial-body recordings into degree-matched tissue graphs."""

import argparse
from datetime import datetime, timezone
import gzip
from itertools import product
import json
from pathlib import Path

import numpy as np

LEVELS = (4, 8, 16)
ARMS = (0, 1, 2, 3)
LATERAL = ((0, 1), (1, 3), (3, 2), (2, 0))
LAYOUTS = ("continuous", "seams", "rewired")
CONTRASTS = {"self_object": 0, "between_object": 1}
PULSE = 8
SPAN = 64
MAX_WINDOWS = 6


def network(levels, seed, layout):
    # Keep the longitudinal backbone and the weighted degree of every patch.
    edges = [(i * levels + k, i * levels + k + 1, 1.0)
             for i, k in product(ARMS, range(levels - 1))]
    rng = np.random.default_rng(seed)
    even = np.arange(0, levels, 2)
    endpoints = [rng.permutation(even) if layout == "rewired" else even for _ in ARMS]
    for a, b in LATERAL:
        if layout == "continuous":
            edges.extend((a * levels + k, b * levels + k, 0.6) for k in range(levels))
        else:
            edges.extend((a * levels + int(k), b * levels + int(j), 0.6)
                         for k, j in zip(endpoints[a], endpoints[b], strict=True))
            for k in range(1, levels, 4):
                edges.extend((i * levels + k, i * levels + k + 2, 0.6) for i in (a, b))
    adjacency = np.zeros((levels * len(ARMS),) * 2)
    for i, j, strength in edges:
        adjacency[i, j] += strength
        adjacency[j, i] += strength
    degree = adjacency.sum(axis=1)
    symmetric = adjacency / np.sqrt(degree[:, None] * degree)
    modes = np.linalg.eigvalsh(symmetric)
    poles = [np.linalg.eigvals([[0.4 + 0.6 * 1.08 * mode, -0.6], [0.14 * 0.5, 0.86]])
             for mode in modes]
    return adjacency / degree[:, None], dict(edges=edges, degree=degree.tolist(),
                                             radius=float(np.max(np.abs(poles))))


def step(state, drive, graph):
    activity, adapted = state
    return (0.4 * activity + 0.6 * np.tanh(1.08 * (activity @ graph.T) - adapted + drive),
            0.86 * adapted + 0.14 * 0.5 * activity)


def input_field(frames, levels):
    denom = 4 + frames[..., :4].sum(axis=-1, keepdims=True)
    pressure = 0.65 * frames[..., :4] / denom
    support = 0.14 * np.tanh(frames[..., 4] / 0.4) + 0.10 * frames[..., 5]
    components = np.concatenate((pressure, support[..., None]), axis=-1)
    return components.reshape(len(frames), len(ARMS), levels, 16 // levels, -1).mean(axis=3)


def windows(frames, kind):
    force = frames[..., :4].sum(axis=-2)
    candidates = []
    for t in range(SPAN, len(force) - SPAN + 1):
        block = force[t:t+PULSE]
        for a, b in product(ARMS, repeat=2):
            if a == b:
                continue
            left, right = block[:, a, kind], block[:, b, 2]
            if np.any((left > 0) & (right > 0)):
                strength = min(left.sum(), right.sum())
                candidates.append((float(strength), t, a, b))
    selected = []
    for strength, t, a, b in sorted(candidates, key=lambda row: (-row[0], row[1:])):
        if all(abs(t - row["tick"]) >= SPAN for row in selected):
            selected.append(dict(tick=t, arm_a=a, arm_b=b, contact_a=kind, force_score=strength))
            if len(selected) == MAX_WINDOWS:
                break
    return sorted(selected, key=lambda row: row["tick"])


def trajectory(components, graph):
    drive = components.sum(axis=-1).reshape(len(components), -1)
    state = (np.zeros(drive.shape[1]), np.zeros(drive.shape[1]))
    states = [state]
    for local_drive in drive:
        state = step(state, local_drive, graph)
        states.append(state)
    return states


def response_metrics(a, b, joint, interaction, window, source_peak):
    energy_a, energy_b = (np.abs(response[PULSE:]).sum(axis=0) for response in (a, b))
    sum_a, sum_b = energy_a.sum(), energy_b.sum()
    assert sum_a > 0 and sum_b > 0
    dist_a, dist_b = energy_a / sum_a, energy_b / sum_b
    aa, bb = window["arm_a"], window["arm_b"]
    # Write a local axial neighbourhood at the same levels on the other arm.
    near = slice(max(0, source_peak - 1), source_peak + 2)
    opposite = dist_a[bb].sum()
    persistence, spread = [], []
    for response in (a, b):
        absolute = np.abs(response)
        peak = absolute.max()
        above = absolute > 0.05 * peak
        last = np.flatnonzero(above.any(axis=(1, 2)))[-1]
        persistence.append(dict(ticks=int(max(0, last + 1 - PULSE)), censored=bool(last == SPAN - 1)))
        spread.append(int(above.any(axis=0).sum()))
    return dict(retention=float((dist_a[aa].sum() + dist_b[bb].sum()) / 2),
                overlap=float(np.minimum(dist_a, dist_b).sum()), energy=float(sum_a + sum_b),
                opposite=float(opposite),
                axial_share=float(dist_a[bb, near].sum() / opposite) if opposite > 0 else None,
                interaction=float(np.abs(interaction).sum() / np.abs(joint).sum()),
                spread=spread, persistence=persistence)


def intervention(components, graph, states, window):
    t, arm_a, arm_b, kind = (window[key] for key in ("tick", "arm_a", "arm_b", "contact_a"))
    source_peak = int(np.argmax(components[t:t+PULSE, arm_a, :, kind].sum(axis=0)))
    # Background, A only, B only, and both.
    drive = np.repeat(components[t:t+SPAN, None], 4, axis=1)
    drive[:PULSE, :2, arm_b, :, 2] = 0
    drive[:PULSE, 0:3:2, arm_a, :, kind] = 0
    levels = components.shape[2]
    packed = drive.sum(axis=-1).reshape(SPAN, 4, -1)
    state = tuple(np.repeat(values[None], 4, axis=0) for values in states[t])
    traces = []
    for i, local in enumerate(packed):
        state = step(state, local, graph)
        assert np.allclose(state[0][-1], states[t+i+1][0], atol=1e-12, rtol=0)
        traces.append(state[0].reshape(4, len(ARMS), levels))
    background, left, right, both = np.stack(traces, axis=1)
    a, b, joint = left - background, right - background, both - background
    interaction = joint - a - b
    scores = response_metrics(a, b, joint, interaction, window, source_peak)
    return dict(metrics=scores, a=a.tolist(), b=b.tolist(), joint=joint.tolist())


def run(path):
    body = json.loads(gzip.decompress(path.read_bytes()))
    worlds = []
    for recorded in body:
        seed = recorded["seed"]
        frames = np.asarray(recorded["runs"][0]["observations"])
        assert frames.shape == (1200, 4, 16, 6) and np.isfinite(frames).all()
        found = {name: windows(frames, kind) for name, kind in CONTRASTS.items()}
        for levels in LEVELS:
            components = input_field(frames, levels)
            arms = {}
            for layout in LAYOUTS:
                graph, shape = network(levels, seed, layout)
                assert np.allclose(shape["degree"], network(levels, seed, "continuous")[1]["degree"])
                states = trajectory(components, graph)
                response = {name: [intervention(components, graph, states, window) for window in events]
                            for name, events in found.items()}
                arms[layout] = dict(graph=shape, responses=response)
            worlds.append(dict(seed=seed, levels=levels, windows=found, layouts=arms))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = Path(__file__).with_name("results") / f"tentacle_tissue_{stamp}.json.gz"
    payload = json.dumps(dict(input_file=path.name, pulse=PULSE, span=SPAN, worlds=worlds),
                         separators=(",", ":"), allow_nan=False)
    with output.open("xb") as file:
        file.write(gzip.compress((payload + "\n").encode(), mtime=0))
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    run(parser.parse_args().inputs)
