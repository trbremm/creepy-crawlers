"""Train the internal pulse port and audit causal controls in disconnected swims."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import numpy as np
from .kraken_routes import ROOT, run


def audit(folder):
    def read(name):
        return json.loads((folder / (name + ".json")).read_bytes())
    version = read("genome")["version"]
    strong = version == 7
    summary = {}
    all_rows = []
    phase_rows = []
    survey = []
    for i in range(3):
        data = read(f"tide{i}")
        assert len(data["train"]) == 16
        rows = data["rows"]
        assert len(rows) == (72 if strong else 48)
        assert len({(r["convention"], r["delay"], r["bits"], r["name"]) for r in rows}) == len(rows)
        all_rows.extend(rows)
        if strong:
            phase = read(f"phase{i}")
            assert len(phase) == 128 * 8 * 2
            phase_rows.extend(phase)
            levels = {(1-2*r["index"], r["delay"], r["bits"]): r["level"] for r in phase}
            for r in rows:
                if r["name"] == "live":
                    assert abs(r["level"] - levels[r["convention"], r["delay"], r["bits"]]) < 1e-10
            if i == 0:
                for film in read("film"):
                    row, = [r for r in rows if r["convention"] == 1 and r["name"] == "live"
                            and r["bits"] == 3 and r["delay"] == film["delay"]]
                    for key in ["level", "flow", "at", "first"]:
                        assert film[key] == row[key]
        else:
            samples = np.asarray(read(f"survey{i}"))
            x = samples * (-1.) ** np.arange(len(samples))[:, None, None]
            survey.append((np.linalg.norm(x.mean(0), axis=-1) /
                           np.linalg.norm(x, axis=-1).mean(0)).tolist())
    for r in all_rows:
        assert r["target"] == (1 if r["bits"] == 3 else -1) * r["convention"] * (-1)**r["delay"]
    for delay in ([14, 34] if strong else [14]):
        panel = [r for r in all_rows if r["delay"] in (delay, delay+1)]
        summary[delay] = stats = {}
        for name in sorted({r["name"] for r in panel}):
            part = [r for r in panel if r["name"] == name]
            assert len(part) == 24
            right = [r for r in part if r["first"] == r["target"] and r["at"] > 0]
            stats[name] = dict(first=len(right), held=sum(r["held"] >= 25 for r in right),
                               immediate=sum(r["at"] == 0 for r in part))
        if strong:
            live = [r for r in panel if r["name"] == "live"]
            swap = [r for r in panel if r["name"] == "swap"]
            stats["switched"] = sum(x["first"] * y["first"] < 0 for x,y in zip(live, swap, strict=True))
    if strong:
        summary["phase"] = dict(starts=len(phase_rows)//8,
            correct_phase=sum((r["level"]-.96)*r["stable"] > 0 for r in phase_rows[::8]),
            signs=sum(r["drive"]*r["target"] > 0 for r in phase_rows),
            errors_by_word=[sum(r["bits"] == b and r["drive"]*r["target"] <= 0 for r in phase_rows) for b in range(8)])
    else:
        summary["coherence"] = survey
    print(summary)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


def grow(folder, version):
    assert version in (6, 7)
    folder.mkdir(parents=True, exist_ok=False)
    g = json.loads((ROOT / "kraken/results/spectrum-v2/genome.json").read_bytes())
    g["version"] = version
    (folder / "genome.json").write_text(json.dumps(g, indent=2) + "\n")
    with ThreadPoolExecutor(3) as pool:
        for job in (["tide", "phaseTest"] if version == 7 else ["pulseSurvey", "tide"]):
            list(pool.map(lambda i: run(folder, job, i), range(3)))
    if version == 7:
        run(folder, "tideFilm", 0)
    audit(folder)


if __name__ == "__main__":
    grow(Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv)>2 else 7)
