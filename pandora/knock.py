"""Read-only, redacted Knock Twice monitor. No hardware entry point."""

import json
from sphero import knock


def sessions():
    return [p.stem for p in reversed(knock.paths()) if p.stem.isdecimal()]


def view(key):
    if not key.isascii() or not key.isdecimal():
        raise ValueError("Invalid run")
    path = knock.RUNS / (key + ".jsonl")
    if path.is_symlink() or path.stat().st_size > 8_000_000:
        raise ValueError("Unknown trace")
    result = dict(frames=[], state="Recording or interrupted")
    with path.open("rb") as stream:
        for line in stream:
            if not line.endswith(b"\n"):
                break
            row = json.loads(line)
            event = row["event"]
            if event == "start":
                result.update(
                    stage=row["stage"],
                    mode=row["mode"],
                    angle=row["angle"],
                    pattern=row["pattern"],
                )
            if event == "frame":
                sample = row["sample"]
                result["frames"].append(
                    dict(
                        row["mind"][result["mode"]],
                        tick=row["tick"],
                        acc=sample["acc"],
                        pos=sample["pose"]["pos"],
                        applied=row["applied"] if row["sent"] is not None else None,
                        elapsed_ms=1000 * row["elapsed"],
                        time=row["t"],
                    )
                )
            if event == "summary":
                result.update(
                    state="Passed" if row["passed"] else "Held",
                    summary={
                        k: row.get(k)
                        for k in (
                            "mean_ms",
                            "max_ms",
                            "hits",
                            "travel_mm",
                            "external_mm",
                            "error",
                        )
                    },
                )
    return result
