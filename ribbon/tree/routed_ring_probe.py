"""Replay a live eight-leaf route change into two frozen shelf ring bits."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import gzip
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch

# The phase-reader import loads a legacy sphere module that changes Torch's
# default dtype. Load the shelf port's constants before that happens.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from memory.bitschool import DN, lib, run, slots_for
from routed_latch_probe import AMPLITUDE, FAST, LANES, PhaseReader, check_case, contract
from router_field import COPIES, SEEDS, SOURCE, Router, hearing, layout, live_labels, step


PLACEMENTS = (6221, 6222, 6223)
PART = "bit_ring_b4_s2"
SLICES = 3
TICKS = 98  # through tick 97, 60 ticks after the last possible pulse at 37
PRIME = 64
ARMS = ("bound", "unbound", "marker_only", "payload_only")


@dataclass(frozen=True)
class Request:
    start: int
    marker: int
    payload: int
    last_write: int
    sign: int = 1
    cancel: int | None = None


FIXTURES = {
    "stale_route": (Request(0, 0, 0, 4),),
    "payload_first": (Request(0, 6, 4, 6),),
    "address_first": (Request(0, 4, 6, 6),),
    "withdrawal": (Request(0, 4, 6, 6, cancel=5),),
    "repeat_overwrite": (Request(0, 4, 4, 4), Request(16, 20, 20, 20),
                         Request(32, 36, 36, 36, sign=-1)),
}


def routes(model, labels, varied, links, fixture):
    """Keep router recurrence live, changing the address without clearing the old path."""
    state = torch.zeros(8, 15, dtype=links.dtype)
    old = torch.arange(8) ^ 4
    for _ in range(12):
        state = step(model, state, labels[old], links, True)
    rows = []
    for tick in range(TICKS):
        state = step(model, state, varied, links, fixture != "withdrawal" or tick < 5)
        rows.append(state[:, -8:].numpy())
    return np.stack(rows, axis=1)


def commands(route, requests, arm, target, rival, sign):
    reader = PhaseReader()
    field = np.full(LANES, -AMPLITUDE)
    phase = -1
    held_payload = -sign
    events = []
    starts = {request.start: request for request in requests}
    for tick, receivers in enumerate(route):
        if tick in starts:
            request = starts[tick]
            reader.begin()
            used = False
        if tick == request.marker:
            phase *= -1
        if tick == request.payload:
            held_payload = request.sign * sign
        field += FAST * (AMPLITUDE * phase - field)
        marker_ready = reader.step(field)
        payload_ready = tick >= request.payload
        active = np.flatnonzero(receivers > .5).tolist()
        if used or (request.cancel is not None and tick >= request.cancel) or len(active) != 1:
            continue
        leaf = active[0]
        if leaf not in (target, rival) or (arm != "unbound" and leaf != target):
            continue
        if (arm == "payload_only" or marker_ready) and (arm == "marker_only" or payload_ready):
            used = True
            events.append((tick, int(leaf != target), held_payload))
    return tuple(events)


def expected(requests, sign):
    windows = [(max(r.marker, r.payload), r.last_write, r.sign * sign)
               for r in requests if r.cancel is None]
    reads = [(r.last_write + 1, r.sign * sign if r.cancel is None else -sign)
             for r in requests]
    return windows, reads


def delivery(events, windows):
    assigned = set()
    bad = 0
    for tick, sink, sign in events:
        match = next((i for i, (start, end, value) in enumerate(windows)
                      if start <= tick <= end and sink == 0 and sign == value), None)
        if match is None or match in assigned:
            bad += 1
        else:
            assigned.add(match)
    return bad, len(windows) - len(assigned)


@lru_cache(maxsize=None)
def exact_receiver(events, reads, initial):
    accepted = {sink: [(tick + 2, sign) for tick, dest, sign in events if sink == dest]
                for sink in range(2)}
    inputs, checks = {}, []
    for sink in range(2):
        writes = [(0, initial), *accepted[sink]]
        for port, sign in (("set", 1), ("clear", -1)):
            inputs[f"{port}_{sink}"] = {
                "default": False, "at": {str(tick): True for tick, value in writes if value == sign}}
        checks.extend(dict(tick=tick + 2, port=f"held_{sink}",
                           equals=(value if sink == 0 else initial) == 1) for tick, value in reads)
    case = dict(name="routed_ring", ticks=TICKS + 2, inputs=inputs, checks=checks)
    mismatch, held = check_case(contract(2), case)
    return mismatch is None, 2 * np.asarray(held[2:], dtype=int) - 1


def drives(events, duration, initial, sink):
    drive = np.zeros(PRIME + TICKS, dtype=np.float32)
    drive[:4] = initial
    for tick, dest, sign in events:
        if dest == sink:
            drive[PRIME + tick:PRIME + tick + duration] = .5 * sign
    return drive


def ring_receivers(part, density, placement, cases):
    """Reuse the shelf mirror readout, batching only identical drive histories."""
    by_sink = []
    for sink in range(2):
        keys = {
            (tuple((t, d, s) for t, d, s in events if d == sink), duration, initial)
            for events, duration, initial in cases
        }
        keys = sorted(keys)
        drive = torch.from_numpy(np.stack([drives(*key, sink) for key in keys]))
        rng = np.random.default_rng(np.random.SeedSequence([placement, 8317, sink]))
        strip = DN.DenseStrip(slots_for(part, SLICES), density, True, rng, loop=True)
        output = run(strip, drive, SLICES).mean(dim=2).numpy()[:, PRIME - 1:]
        by_sink.append(dict(zip(keys, output)))
    return {
        (events, duration, initial): np.stack([
            by_sink[sink][tuple((t, d, s) for t, d, s in events if d == sink), duration, initial]
            for sink in range(2)
        ], axis=1) for events, duration, initial in cases
    }


def retained(trace, reads, initial, threshold):
    return all((trace[tick] * [sign, initial] > threshold).all() for tick, sign in reads)


def controls(route, fixture, target, rival):
    def active(tick):
        return np.flatnonzero(route[tick] > .5).tolist()

    if fixture == "withdrawal":
        return dict(settled=active(4) == [target], residual=active(6) == [target],
                    released=not active(9))
    controls = dict(settled=all(active(t) == [target] for t in (4, 6)))
    if fixture == "stale_route":
        controls["stale_lone"] = active(0) == [rival]
    return controls


def fixtures(models, placement, copies):
    labels, varied = live_labels(3, 1000 + placement)
    cloud = layout(3, copies, placement)
    for seed, router in models.items():
        links = next(matrix for arm, matrix, _ in hearing(cloud, router) if arm == "paired")
        for fixture, requests in FIXTURES.items():
            routed = routes(router, labels, varied, links, fixture)
            for target, sign in product(range(8), (-1, 1)):
                rival = target ^ 4
                route = routed[target]
                protocol = controls(route, fixture, target, rival)
                windows, reads = expected(requests, sign)
                yield seed, fixture, target, sign, route, protocol, windows, reads


def results(models, part, placement, copies):
    trials = list(fixtures(models, placement, copies))
    ring_cases = set()
    received = []
    for seed, fixture, target, sign, route, protocol, windows, reads in trials:
        requests = FIXTURES[fixture]
        events = {arm: commands(route, requests, arm, target, target ^ 4, sign) for arm in ARMS}
        events["direct"] = tuple((end, 0, value) for _, end, value in windows)
        ring_cases.update((history, duration, -sign) for history in events.values() for duration in (1, 2))
        received.append(events)

    rings = ring_receivers(part, copies / 2, placement, ring_cases)
    for trial, events in zip(trials, received):
        seed, fixture, target, sign, route, protocol, windows, reads = trial
        initial = -sign
        for arm, history in events.items():
            bad, missed = delivery(history, windows)
            exact_ok, exact = exact_receiver(history, tuple(reads), initial)
            assert exact_ok == retained(exact, reads, initial, 0)
            row = dict(seed=seed, fixture=fixture, target=target, rival=target ^ 4, sign=sign,
                       placement=placement, density=copies / 2, arm=arm, protocol={k: bool(v) for k, v in protocol.items()},
                       events=history, unauthorized=bad, missed=missed,
                       exact_deadline=exact_ok, exact_rival=bool((initial * exact[:, 1] > 0).all()))
            last_sign = reads[-1][1]
            late = [(tick + 8, value) for tick, value in reads]
            curves = {}
            for duration in ((2,) if arm == "direct" else (1, 2)):
                output = rings[history, duration, initial]
                trace = output[1:]
                row[f"ring{duration}"] = dict(
                    primed=bool((initial * output[0] > .3).all()),
                    deadline=retained(trace, reads, initial, .3),
                    settled=retained(trace, late, initial, .3),
                    held=retained(trace, [(TICKS - 1, last_sign)], initial, .3),
                    rival=bool((initial * trace[:, 1] > .3).all()),
                    readings=trace[[tick for tick, _ in reads]].tolist(),
                )
                curves[str(duration)] = trace.tolist()
            replay = None
            if seed == 2 and target == 4 and sign == 1 and placement == PLACEMENTS[0] and copies == 2:
                replay = dict(**row, reads=reads, exact=exact.tolist(), ring=curves,
                              receivers=route[:, [target, target ^ 4]].tolist())
            yield row, replay


def tally(counts, row):
    key = f'{row["density"]:g}x/{row["fixture"]}/{row["arm"]}'
    count = counts[key]
    count["trials"] += 1
    for key in ("unauthorized", "missed", "exact_deadline", "exact_rival"):
        count[key] += row[key]
    count["delivery"] += row["unauthorized"] == row["missed"] == 0
    for check, passed in row["protocol"].items():
        count[f"route_{check}"] += passed
    for duration in (1, 2):
        scores = row.get(f"ring{duration}", {})
        for read in ("primed", "deadline", "settled", "held", "rival"):
            if scores:
                count[f"ring{duration}_{read}"] += scores[read]


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--replay", type=Path, help="Fresh JS replay path for the router page")
    args = parser.parse_args()
    args.output.mkdir()
    torch.set_num_threads(1)
    torch.set_default_dtype(torch.float32)
    DN.JIT1 = 1
    weights = json.loads(SOURCE.read_text(encoding="utf-8"))["weights"]
    models = {}
    for seed in SEEDS:
        router = Router()
        router.load_state_dict({key: torch.tensor(value) for key, value in weights[f"hyp:{seed}"].items()})
        router.radius.fill_(.8)
        models[seed] = router

    counts = defaultdict(lambda: defaultdict(int))
    part = lib.load(PART)
    replay = []
    with (args.output / "trials.jsonl.gz").open("xb") as file, gzip.GzipFile(fileobj=file, mode="wb", mtime=0) as raw:
        for placement, copies in product(PLACEMENTS, COPIES):
            for row, example in results(models, part, placement, copies):
                tally(counts, row)
                raw.write((json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n").encode())
                if example is not None:
                    replay.append(example)
            print(f"Finished placement {placement}, {copies / 2:g}x", flush=True)

    (args.output / "summary.json").write_text(json.dumps(counts, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.replay:
        with args.replay.open("x", encoding="utf-8", newline="\n") as file:
            file.write("window.ROUTED_RING_REPLAY = "
                       + json.dumps(replay, separators=(",", ":"), allow_nan=False) + ";\n")


if __name__ == "__main__":
    main()
