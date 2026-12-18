"""Grow a common Kraken birth and test acquired harmonic preferences offline."""
from .kraken_routes import ROOT, run
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
import sys


def audit(folder):
    def read(name):
        return json.loads((folder / (name + ".json")).read_bytes())
    panels = [read(f"panel{i}") for i in range(3)]
    rows = [r for p in panels for r in p["rows"]]
    keys = {(r["i"], r["world"], r["delta"], r["bits"], r["name"]) for r in rows}
    assert len(keys) == len(rows) == 6 * 2 * 4 * 8 * 4
    result = {"languages": panels[0]["languages"], "dominant": [], "body": {}, "isolated": {}}
    for i in range(6):
        peak, = {r["peak"] for r in rows if r["i"] == i}
        result["dominant"].append(peak)
    for radius in range(3):
        part = [r for r in rows if abs(r["delta"]) == radius]
        result["body"][radius] = counts = {}
        for name in ("live", "fixed", "equal", "swap"):
            block = [r for r in part if r["name"] == name]
            assert len(block) == (192 if radius == 1 else 96)
            for r in block:
                assert r["target"] == r["world"] * (1 if r["bits"].bit_count() >= 2 else -1)
            correct = [r for r in block if r["first"] == r["target"] and r["at"] > 0]
            counts[name] = dict(n=len(block), first=len(correct), held=sum(r["held"] >= 25 for r in correct),
                                immediate=sum(r["at"] == 0 for r in block))
        probe = [r for r in read("probe") if r["radius"] == radius]
        result["isolated"][radius] = dict(n=sum(r["n"] for r in probe),
            **{key: sum(r["scores"][key] for r in probe) for key in probe[0]["scores"]})
    print(json.dumps(result))
    (folder / "summary.json").write_text(json.dumps(result, indent=2) + "\n")


def transfer_audit(folder):
    probe = json.loads((folder / "probe.json").read_bytes())
    peaks = {r["rate"]: r["peak"] for r in probe}
    assert len(set(peaks.values())) == len(peaks) == 12
    assert all(rate * peak % 35 in (3, 32) for rate, peak in peaks.items())
    body = [r for i in range(3) for r in json.loads((folder / f"transfer{i}.json").read_bytes())]
    assert len(body) == len({(r["rate"], r["world"], r["bits"], r["name"]) for r in body}) == 144
    for r in body:
        assert r["peak"] == peaks[r["rate"]]
        assert r["target"] == r["world"] * (1 if r["bits"].bit_count() >= 2 else -1)
    result = {"dominant": peaks, "isolated": {}, "body": {}}
    for radius in range(3):
        part = [r for r in probe if r["radius"] == radius]
        result["isolated"][radius] = dict(n=sum(r["n"] for r in part),
            **{key: sum(r["scores"][key] for r in part) for key in part[0]["scores"]})
    for name in ("live", "equal", "smooth"):
        rows = [r for r in body if r["name"] == name]
        assert len(rows) == 48
        correct = [r for r in rows if r["first"] == r["target"] and r["at"] > 0]
        held = [r for r in correct if r["held"] >= 25]
        result["body"][name] = dict(n=len(rows), first=len(correct), held=len(held),
            by_rate=[sum(r["rate"] == rate for r in held) for rate in range(1, 4)],
            immediate=sum(r["at"] == 0 for r in rows))
    print(json.dumps(result))
    (folder / "summary.json").write_text(json.dumps(result, indent=2) + "\n")


def grow(folder, version=5):
    assert version in (4, 5)
    folder.mkdir(parents=True, exist_ok=False)
    g = json.loads((ROOT / "kraken/results/routes-v1/genome.json").read_bytes())
    g.update(version=version, orders=[2, 3], rate=.25 if version == 5 else 1)
    (folder / "genome.json").write_text(json.dumps(g, indent=2) + "\n")
    subprocess.run(["node", "kraken/spectrum_probe.mjs", folder], check=True, cwd=ROOT)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i: run(folder, "transfer" if version == 5 else "spectrum", i), range(3)))
    (transfer_audit if version == 5 else audit)(folder)


if __name__ == "__main__":
    grow(Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv) > 2 else 5)
