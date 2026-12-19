"""Run from 4ab0f71b0 plus this file, with f432d933 available locally."""
import argparse
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

SOURCE = "f432d933297b0a037def3754d475eee2f8212d91"
BASE = "4ab0f71b05e82c61f5544d059f97d1c46c046135"


def archive(root, rev, files):
    data = subprocess.check_output(["git", "archive", "--format=zip", rev, *files])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extractall(root)


def replace_once(path, old, new):
    text = path.read_text()
    assert text.count(old) == 1, old
    path.write_text(text.replace(old, new))


def fixed(root):
    from mendel import lumen, spark_ii
    from pandora import seam_births
    from pandora.test_spark_ii import packet
    from unittest.mock import patch
    outputs = {}
    with patch.object(seam_births, "ROOT", root):
        for core, gene in (("spark_ii", spark_ii), ("lumen", lumen)):
            samples = [packet(i) for i in range(20)]
            samples[0]["ports"]["applied_roll"] = [0, 0]
            with seam_births.worker(core) as call:
                board = gene.grow(gene.write())
                full = call(board, None, samples)
                half = call(board, None, samples[:10])
                frozen = call(board, None, samples, noWrite=True)
                assert full["state"] != frozen["state"]
            with seam_births.worker(core) as call:
                resumed = call(board, half["state"], samples[10:])
                assert resumed["state"] == full["state"]
                assert resumed["rows"] == full["rows"][10:]
            outputs[core] = full, frozen, half, resumed
    return outputs


def audit(root, section):
    from pandora.seam_births import core_command
    files = [a.split("=", 1)[1] for a in core_command("lumen") if a.startswith("--allow-fs-read=")]
    archive(root, BASE, files + ["pandora/rings.mjs"])
    if section != 'panels':
        before = fixed(root)
    voice = root / "volumes/voice.mjs"
    src = subprocess.check_output(["git", "show", SOURCE + ":volumes/voice.mjs"]).decode()
    extra = src[src.index("  // Add simultaneous"):src.index("  return {step,pulse,excite")]
    replace_once(voice, "  return {step,pulse,", extra + "  return {step,pulse,excite,")
    if section != 'panels':
        assert fixed(root) == before
        print("Fixed Spark II and Lumen matched, including noWrite and restart", flush=True)
    if section == 'fixed':
        return
    names = subprocess.check_output(["git", "diff", "--diff-filter=A", "--name-only",
                                     BASE + "..." + SOURCE, "--", "mendel", "pandora", "volumes"]).decode().splitlines()
    archive(root, SOURCE, names + ["fusion/inquiry/held.json", "fusion/value/held.json", "fusion/value/stress.json"])
    for package in ("mendel", "pandora"):
        (root / package / "__init__.py").write_text("from pkgutil import extend_path\n__path__=extend_path(__path__, __name__)\n")
    run = [sys.executable, "-B", "-m"]
    # Reuse the live schedule without sending chooser requests. A null
    # reply retires the pending debit without writing a new answer.
    js = root / "pandora/value.mjs"
    replace_once(js, "organ.hear(answer)", "organ.hear(mode==='passive'?null:answer)")
    replace_once(js, "for(const mode of modes){", "for(const mode of [...modes,'passive']){")
    replace_once(js, "if(mode==='shuffle'){", """if(mode==='passive'){
      for(const [t,k] of results[world].live.probes)schedule.set(t,k);
    }
    if(mode==='shuffle'){""")
    replace_once(js, "mode==='none'||", "mode==='passive'||mode==='none'||")
    for study, panel in (("value", "stress"), ("value", "held"), ("inquiry", "held")):
        path = root / "result.json"
        subprocess.run(run + ["pandora." + study, "--" + panel, "--out", str(path)],
                       cwd=root, env=dict(os.environ, PYTHONPATH=str(Path.cwd())), check=True, stdout=subprocess.DEVNULL)
        rows = json.loads(path.read_bytes())
        expected = json.loads((root / "fusion" / study / (panel + ".json")).read_bytes())
        for world in rows[0]["results"]:
            arms = [r["results"][world] for r in rows]
            for arm in arms:
                if study == "value":
                    for key in ("moves", "probes", "truth", "answers", "doubts"):
                        assert arm["live"][key] == arm["passive"][key], key
                else:
                    assert arm["live"]["motionHash"] == arm["cut"]["motionHash"]
            fields = ("errors", "unknown", "loss") if study == "value" else ("misses", "extras")
            for mode in arms[0]:
                totals = [round(sum(a[mode]["score"][k] for a in arms), 4) for k in fields]
                print(study, panel, world, mode, *totals, sum(len(a[mode]["probes"]) for a in arms), flush=True)
            for arm in arms:
                arm.pop("passive", None)
        assert rows == expected, panel
        print("Original rows matched", study, panel, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", choices=("all", "fixed", "panels"), default="all")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    with tempfile.TemporaryDirectory() as folder:
        audit(Path(folder), args.section)
