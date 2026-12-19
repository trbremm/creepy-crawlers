"""Replay #824 from the frozen source, with crossed outlets on the same words."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tempfile
import zipfile

SOURCE = "b748fcc7dfafafcc433d8f1c45b2fa05674b8f51"
ROOT = Path(__file__).resolve().parents[1]
JOBS = ("beat", "stress", "wider")


def prepare(root):
    archive = root / "source.zip"
    subprocess.run(["git", "archive", "--format=zip", "-o", archive, SOURCE,
                    "volumes/*.cjs", "volumes/results/genome_colonies.json", "docs/kraken", "docs/tentacle", "mendel", "kraken/routes.mjs",
                    "kraken/results/rhythm-v1", "kraken/results/routes-v1"], cwd=ROOT, check=True)
    with zipfile.ZipFile(archive) as source:
        source.extractall(root)
    script = root / "kraken/routes.mjs"
    code = script.read_text(encoding="utf8")
    # Keep trial and school intact. Record the state just before food placement.
    for old, new in [
        ("before=[...sea.d.qpos,...sea.d.qvel]",
         "before=[...sea.d.qpos,...sea.d.qvel,...sea.brain.lobes.map(l=>l.channel.flow)]"),
        ("lag:4,angle:1.14,r:1.53});",
         "lag:4,angle:1.14,r:1.53,audit:true,cut:{reverseValve:process.argv[5]==='cross'}});"),
    ]:
        if code.count(old) != 1:
            raise ValueError(old)
        code = code.replace(old, new)
    script.write_text(code, encoding="utf8")
    for mode in ("straight", "cross"):
        (root / mode).mkdir()
        (root / mode / "genome.json").write_bytes((root / "kraken/results/routes-v1/genome.json").read_bytes())


def run(root, mode, job, index):
    subprocess.run(["node", "kraken/routes.mjs", mode, job, str(index), mode],
                   cwd=root, check=True, stdout=subprocess.DEVNULL)
    name = "pilot.json" if job == "pilot" else f"{job}{index}.json"
    rows = json.loads((root / mode / name).read_bytes())
    if mode == "straight":
        archived = json.loads((root / "kraken/results/routes-v1" / name).read_bytes())
        assert [{k: v for k, v in row.items() if k != "before"} for row in rows] == archived, name
    return rows


def compare(root, index):
    results = {}
    for job in JOBS:
        straight, cross = [run(root, mode, job, index) for mode in ("straight", "cross")]
        pairs = []
        for a, b in zip(straight, cross, strict=True):
            for key in ("before", "flow", "world", "bits", "delta", "target", "onsets"):
                assert a[key] == b[key], (job, index, key)
            assert len(a["flow"]) == 8
            others = [(a["bits"] >> j) & 1 for j in range(3) if j != index]
            pairs.append(dict(background=index, world=a["world"], bits=a["bits"], ticks=a["delta"],
                              conflict=others[0] != others[1], target=a["target"],
                              straight=[a["first"], a["at"], a["held"]],
                              cross=[b["first"], b["at"], b["held"]]))
        results[job] = pairs
    return results


def main():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        prepare(root)
        pilot = run(root, "straight", "pilot", 0)
        print("pilot", len(pilot), [p["first"] for p in pilot], flush=True)
        with ThreadPoolExecutor(3) as pool:
            panels = list(pool.map(lambda i: compare(root, i), range(3)))
    for job in JOBS:
        rows = [row for panel in panels for row in panel[job]]
        print(job, len(rows), "reversed", sum(r["straight"][0] * r["cross"][0] == -1 for r in rows))
        for mode in ("straight", "cross"):
            correct = [r for r in rows if r[mode][0] == r["target"] and r[mode][1] > 0]
            print(mode, "first", len(correct), "held", sum(r[mode][2] >= 25 for r in correct))
        for row in rows:
            if row["straight"][0] != row["target"] or row["straight"][2] < 25:
                print(json.dumps(row, separators=(",", ":")))


if __name__ == "__main__":
    main()
