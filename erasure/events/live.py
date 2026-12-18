"""Run a second motor port in an isolated runtime without the reference gate."""
import json
from pathlib import Path
import subprocess
import tempfile

from mendel.event_contact import grow
from .school import HERE


def replay(rows):
    # Rebuild from the saved genomes without the school, teachers or fallback.
    models = [dict(copy=row["copy"], board=grow(row["genome"])) for row in rows]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("event_sheet.mjs", "ouro_temporal.mjs", "voice.mjs"):
            source = (HERE.parents[1]/"volumes"/name).read_text(encoding="utf8")
            if name == "event_sheet.mjs":
                predicate = "    if(mode==='change'&&symbol===previous)return\n"
                assert source.count(predicate) == 1
                source = source.replace(predicate, "")
            (folder/name).write_text(source, encoding="utf8")
        (folder/"exam.mjs").write_bytes((HERE/"exam.mjs").read_bytes())
        result = subprocess.check_output(
            ["node", "--permission", "--allow-fs-read=.", "exam.mjs"],
            input=json.dumps(models).encode(), cwd=folder)
    return json.loads(result)


if __name__ == "__main__":
    print(json.dumps(replay(json.loads((HERE/"results.json").read_bytes())), indent=2))
