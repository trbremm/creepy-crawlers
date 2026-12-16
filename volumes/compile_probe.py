"""Compile one two-path field graph and measure its exact and shelf realizations."""

import json
from pathlib import Path
import sys

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "library"))
import density
import lib
import port


class Graph:
    def __init__(self, spec):
        self.spec = spec
        if spec["inputs"] != ["contact", "motion"] or spec["join"] != "add":
            raise ValueError("This prototype accepts contact and motion at one additive join")
        if [path["source"] for path in spec["paths"]] != spec["inputs"]:
            raise ValueError("Each input needs one directed edge to the join")
        self.paths = []
        for path in spec["paths"]:
            ticks, seams = path["delay"], path["half_turns"]
            if any(type(x) is not int or x < 0 for x in (ticks, seams)):
                raise ValueError("Delays and half-turn counts are natural numbers")
            self.paths.append((ticks, seams % 2 == 1))
        self.feedback = spec.get("return")
        if self.feedback is not None:
            ticks = self.feedback["delay"]
            gain = self.feedback["gain"]
            if type(ticks) is not int or ticks <= 0:
                raise ValueError("Return must have a positive delay to avoid a same-tick cycle")
            if not np.isfinite(gain) or not 0 <= gain <= 1:
                raise ValueError("Return gain must be finite and between zero and one")

    def expression(self, name):
        a, b = self.paths
        flip = lambda edge: str(edge[1]).lower()
        return f"VolumeSeam.join {flip(a)} {flip(b)} {a[0]} {b[0]} {name} {name}"

    def lean_source(self):
        feedback = self.feedback
        a, b = self.paths
        if a[0] != b[0] or a[1] or not b[1]:
            raise ValueError("The concrete Lean check expects the equal-delay even/odd example")
        return (HERE / "Seam.lean").read_text() + (
            f"\nexample (s : VolumeSeam.Stream) (t : Nat) : {self.expression('s')} t = (0, 0) := by\n"
            f"  exact VolumeSeam.aligned_cancel {a[0]} s t\n"
            + (f"\nexample (t : Nat) (ht : {feedback['delay']} ≤ t) : "
               f"t - {feedback['delay']} < t := by\n"
               f"  exact VolumeSeam.delayed_return_uses_earlier_tick {feedback['delay']} t (by decide) ht\n"
               if feedback else "")
        )

    def run(self, stimuli, part=None, scale=1, closed=False):
        sample = stimuli[0, :, 0]
        output = []
        strip = None
        if part is not None:
            strip = density.DenseStrip([None] + [part] * 4, scale, True, np.random.default_rng(843))
            h = strip.zeros(len(sample))
        for t in range(len(stimuli)):
            arrows = torch.zeros_like(sample)
            for i, (ticks, flip) in enumerate(self.paths):
                if t >= ticks:
                    arrows += port.turn(stimuli[t - ticks, :, i], "half" if flip else None)
            if closed and self.feedback and t >= self.feedback["delay"]:
                arrows = arrows + self.feedback["gain"] * output[t - self.feedback["delay"]]
            if strip:
                h, out = strip.step(h, arrows[:, None, :])
                arrows = out[:, 1:, :].mean(dim=1)
            output.append(arrows)
        return torch.stack(output)


DIRECTIONS = torch.tensor([[1., 0.], [0., 1.], [2 ** -0.5, 2 ** -0.5]])
PROBE = slice(20, 50)
AMPLITUDE = 0.25


def probes():
    stimulus = torch.zeros(120, 8, 2, 2)
    for i, arrow in enumerate(DIRECTIONS, 1):
        stimulus[PROBE, i, 0] = AMPLITUDE * arrow
        stimulus[PROBE, i + 3, 0] = -AMPLITUDE * arrow
    stimulus[PROBE, 7] = AMPLITUDE * DIRECTIONS[-1]
    return stimulus


def rms(x):
    return float(x.square().sum(dim=-1).mean().sqrt())


def calibrate(output):
    silence = output[:, :1]
    response = output - silence
    signed = (response[:, 1:4] - response[:, 4:7]) / 2
    readout = []
    for i, axis in enumerate(DIRECTIONS):
        along = signed[:, i] @ axis
        cross = signed[:, i] @ torch.tensor([-axis[1], axis[0]])
        peak = int(along[PROBE.start:].abs().argmax()) + PROBE.start
        readout.append(dict(
            direction=axis.tolist(), projected_gain=float(along[peak] / AMPLITUDE),
            transverse_gain=float(cross[peak] / AMPLITUDE), peak_lag=peak - PROBE.start,
            last_input_window_gain=float(along[PROBE.stop - 10:PROBE.stop].mean() / AMPLITUDE),
        ))
    return dict(
        silence_tail_rms=rms(silence[-30:]), matched_cancel_rms=rms(response[:, 7]),
        probes=readout, output=output.tolist(),
    )


@torch.no_grad()
def bench(graph):
    density.KEEP_HEAR = False
    part = lib.load("relay_avg_s2")
    stimuli = probes()
    rows = []
    for closed in (False, True):
        for label, scale in (("exact", None), *(("relay", x) for x in (0.5, 1, 2, 3))):
            trace = graph.run(stimuli, part if scale else None, scale or 1, closed)
            results = calibrate(trace)
            rows.append(dict(backend=label, density=scale, closed=closed, **results))
    return rows


def load_graph():
    return Graph(json.loads((HERE / "bump_graph.json").read_text()))
