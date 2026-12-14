"""Stationary original BOLT adapter. No drive, LED, calibration or plugin port."""
import json
from pathlib import Path
from statistics import median, pstdev

from sphero import light_compass as recorder


def _episode(path):
    # Check the whole short episode before handing even one observation to a life.
    with Path(path).open("rb") as stream:
        limit = 4 * 1024 * 1024
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Expected a single short recording (at most 4 MiB)")
    rows = [json.loads(line) for line in data.decode("utf-8-sig").splitlines() if line.strip()]
    if len(rows) < 4 or any(type(r) is not dict for r in rows):
        raise ValueError("Incomplete recording")
    header, *points, end = rows
    if (header.get("event") != "session" or header.get("format") != "light-yaw-v1"
            or header.get("source") not in ("hardware", "synthetic")
            or header.get("model") != "BOLT" or header.get("spin") is not False
            or header.get("sensors") != ["attitude", "ambient_light"]
            or header.get("period_ms") != 100):
        raise ValueError("Expected a stationary BOLT light-yaw-v1 recording")
    seconds = recorder.finite(header.get("seconds"))
    if not 0 < seconds <= 60 or end.get("event") != "end" or recorder.finite(end.get("elapsed")) < seconds:
        raise ValueError("Missing or invalid end of recording")
    origin = None
    prev = -1
    for p in points:
        t = recorder.finite(p.get("t"))
        if p.get("event") != "sample" or not 0 <= t < seconds or t <= prev:
            raise ValueError("Invalid sample order")
        if recorder.finite(p.get("lux")) < 0 or not -180 <= recorder.finite(p.get("yaw_deg")) <= 180:
            raise ValueError("Invalid light or yaw")
        if header["source"] == "hardware":
            stamp = recorder.finite(p.get("host_t"))
            if origin is None:
                origin = stamp
            if abs((stamp - origin) - t) > 1e-6:
                raise ValueError("Host and relative times disagree")
        prev = t
    return header, points


def read_header(path):
    return _episode(path)[0]


def read_record(path):
    """Use host arrival order and preserve the original recorder row."""
    for row in _episode(path)[1]:
        yield dict(ms=round(1000 * row["t"], 6), light=row["lux"], yaw=row["yaw_deg"], raw=row)


def summarize(path):
    header, points = _episode(path)
    thirds = [[], [], []]
    for p in points:
        thirds[min(2, int(3 * p["t"] / header["seconds"] + 1e-9))].append(p["lux"])
    intervals = [(b["t"] - a["t"]) * 1000 for a, b in zip(points, points[1:])]
    return dict(model=header["model"], source=header["source"], samples=len(points),
                host_hz=round(1000 * len(intervals) / sum(intervals), 2),
                median_gap_ms=round(median(intervals), 3), max_gap_ms=round(max(intervals), 3),
                lux_medians=[median(x) if x else None for x in thirds],
                baseline_sd_lux=pstdev(thirds[0]) if len(thirds[0]) > 1 else None)


def capture(address, path, expected=None):
    """Owner-only physical entry. No robot is selected implicitly."""
    if Path(path).exists():
        raise FileExistsError(path)
    try:
        from spherov2 import scanner
        from spherov2.toy.bolt import BOLT
    except ImportError as exc:
        raise RuntimeError("Use the hardware Python described in nursery/BODY.md") from exc
    matches = [toy for toy in scanner.find_toys(toy_types=(BOLT,))
               if isinstance(toy, BOLT) and toy.name.startswith("SB-")
               and toy.address.casefold() == address.strip().casefold()]
    if len(matches) != 1:
        raise ValueError("Expected exactly one original SB- BOLT at the scanned address")
    toy = matches[0]
    if expected and toy.name != expected:
        raise ValueError("Body name changed. Preserve this history and use a separate home.")
    print(f"Stationary observation of {toy.name}. Motors unavailable.", flush=True)
    # A timeout leaves the original partial file in place, without an end marker.
    with Path(path).open("x", encoding="utf-8") as stream:
        recorder.record(toy, stream, bolt=True, seconds=15, spin=False)
    return dict(summarize(path), robot=toy.name)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Measure a saved stationary BOLT episode offline.")
    parser.add_argument("path", type=Path)
    print(json.dumps(summarize(parser.parse_args().path), indent=2))
