"""Build a relocatable source kit. Only the listed files enter the archive."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from . import artifacts, builder
from .engine import require

ROOT = builder.HERE.parent
MODULES = """__main__ artifact fly_artifact fly_full_runner emit_js godot_board drf artifacts builder diagrams engine field_board genome kit memory_classes
mixed_board mixed_native morph native_board portable relations robot robot_live shelves
tensor_ir test_builder""".split()
ASSETS = """
LICENSE
library/density_status.py library/density_registry.json
sphero/check_clock_alignment.mjs
docs/volume/bodies.js volumes/body_ports.json volumes/genome_buds.cjs
volumes/body_orbit_79.json volumes/check_bodies.cjs
docs/fly/fly_field.js docs/fly/fly_parts.js
docs/frankenbolt/parts.js docs/frankenbolt/live.js docs/frankenbolt/listening.js
docs/bolt/tapear.js docs/bolt/tapear-weights.js
volumes/native/field_board.cpp volumes/native/field_board.h
volumes/engine.mjs volumes/robot_live.mjs volumes/readouts.cjs
volumes/genome_foragers.cjs volumes/genome_colonies.cjs
volumes/hive_ca/brains.json volumes/hive_ca/grow.cjs volumes/hive_ca/read.cjs
volumes/hive_tm/brains.json volumes/hive_tm/grow.cjs volumes/hive_tm/read.cjs volumes/hive_tm/hatch.cjs
volumes/examples/fly.diagram volumes/examples/relay.diagram
volumes/boards/relay.weights.json volumes/boards/relay.replay.json
volumes/boards/fly.replay.json volumes/boards/mixed.replay.json
""".split()


def sources():
    paths = ASSETS + [f"volumes/{m}.py" for m in MODULES]
    paths += ["volumes/"+p for p in builder.RECIPES.values()]
    for path in sorted((ROOT/"library/parts").glob("*.json")):
        paths.append(path.relative_to(ROOT).as_posix())
        weights = path.with_suffix(".pt")
        if weights.is_file():
            paths.append(weights.relative_to(ROOT).as_posix())
    files = {path:(ROOT/path).read_bytes() for path in paths}
    files["volumes/__init__.py"] = b""
    files["README.md"] = (ROOT/"volumes/BUILDER.md").read_bytes()
    files["volumes/BUILDER.md"] = files["README.md"]
    return files


def pack(out):
    require(not out.exists(), f"Choose a new archive path: {out}")
    files = sources()
    for key in builder.RECIPES:
        files[f"brains/{key}.json"] = (artifacts.encode(builder.make(key))+"\n").encode()
    hashes = {k:hashlib.sha256(v).hexdigest() for k,v in sorted(files.items())}
    files["manifest.json"] = json.dumps(dict(version=1,sha256=hashes), indent=2).encode()
    with tempfile.TemporaryDirectory() as folder:
        archive = Path(folder)/"kit.zip"
        with ZipFile(archive,"w") as z:
            for path, data in sorted(files.items()):
                z.writestr(ZipInfo("DrFrankenstein/"+path), data, compress_type=ZIP_DEFLATED)
        with ZipFile(archive) as z:
            z.extractall(folder)
        root = Path(folder)/"DrFrankenstein"
        subprocess.run([sys.executable,"-E","-S","-B","-m","unittest","volumes.test_builder"],
                       cwd=root,check=True)
        with archive.open("rb") as src, out.open("xb") as dst:
            shutil.copyfileobj(src,dst)
    print(f"Verified {out} | {len(files)} files | {len(builder.RECIPES)} brains")
