"""Run from the root with both source commits fetched. No checkout or network."""
import io
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
SPARK = "42595ea4edfd52379e0fc58203d513b1c51b64f5"
DREAM = "4136911fbb1d4bb0a8b1f5e1c9cd6971da9a627a"


def main():
    old = json.loads(subprocess.check_output(
        ["git", "show", DREAM + ":pandora/dreamscape_effort.json"]))
    assert len(old) == 8
    for case in old:
        stop, forward, reverse = case["probe"]
        assert [x["scale"] for x in case["probe"]] == [0, 1, -1]
        assert stop["dose"] > 0 and stop["deficit"] > 0
        assert all(x["dose"] == x["deficit"] == 0 for x in (forward, reverse))
    genome = "frankenbolt-spark-ii/paired/genome.json"
    files = subprocess.check_output(["git", "archive", "--format=zip", SPARK,
                                     "volumes/*.mjs", "docs/bolt/tapear*.js",
                                     "docs/frankenbolt/tissue.mjs", genome])
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(io.BytesIO(files)) as archive:
            archive.extractall(folder)
        script = Path(folder) / "probe.mjs"
        script.write_bytes((HERE / "direction_probe.mjs").read_bytes())
        rows = json.loads(subprocess.check_output(["node", str(script)], cwd=folder))
    evidence = dict(spark=SPARK, dream=DREAM, archived_probes=len(old), rows=rows)
    (HERE / "direction_probe.json").write_text(
        json.dumps(evidence, indent=1, allow_nan=False) + "\n", encoding="utf8")
    for location in ("centre", "edge"):
        for scale in (1, 0, -1):
            group = [r for r in rows if r["place"] == location and r["scale"] == scale]
            print(location, scale, {k: (min(r[k] for r in group), max(r[k] for r in group))
                                    for k in ("stored", "turn", "here", "there", "cut")})


if __name__ == "__main__":
    main()
