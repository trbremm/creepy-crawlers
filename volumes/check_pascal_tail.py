"""Independently check time windows, paired sums, baseline alignment and peaks."""
from math import isclose

from .pascal_two import read


def verify(record):
    for p, m, total, mass in zip(record["traces"]["positive"], record["traces"]["negative"],
                                 record["signed"], record["mass"], strict=True):
        if p != p[::-1] or m != m[::-1]:
            raise ValueError("Asymmetry")
        if abs((sum(p)-sum(m))/2-total) > 1e-12:
            raise ValueError("Signed total mismatch")
        upper = sum(max(x, y) for x, y in zip(p, m, strict=True))
        if abs(upper-(sum(p)+sum(m))/2-mass) > 1e-12:
            raise ValueError("Absolute mass mismatch")
    if record["peak"] != max(range(len(record["mass"])), key=record["mass"].__getitem__):
        raise ValueError("Peak index mismatch")


def run():
    isolated = read("tail")
    windows = [read(name) for name in ("natural", "natural192_", "natural384_")]
    for key, record in windows[-1].items():
        verify(isolated[key])
        verify(record)
        if isolated[key]["quiet"] != record["quiet"][:97]:
            raise ValueError("Quiet mismatch")
        for old in windows[:-1]:
            for field in ("incoming", "traces"):
                for sign, rows in old[key][field].items():
                    if rows != record[field][sign][:len(rows)]:
                        raise ValueError("Changed prefix")
        values = record["mass"]
        peak = record["peak"]
        signed = record["signed"]
        if not isclose(max(values[-16:])/values[peak], record["tail"]):
            raise ValueError("Tail mismatch")
        print(key, "peak", peak, values[peak], "min", min(signed), signed.index(min(signed)),
              "tail", record["tail"], "late", max(values[1:]), "total", sum(values))


if __name__ == "__main__":
    run()
