"""Check the incompatible v6 readers without merging either branch."""
from pathlib import Path
import json
import subprocess
import tempfile

pins = ("c578109ba", "8e70d603e")


def source(pin, name):
    return subprocess.check_output(["git", "show", f"{pin}:mendel/kraken_{name}.cjs"])


def audit():
    parent = Path("mendel/kraken_rhythm.cjs").resolve()
    for pin in pins:
        assert source(pin, "rhythm").splitlines() == parent.read_bytes().splitlines()
    specimen = json.loads(Path("kraken/results/skin-v1/genome.json").read_bytes())
    specimen["version"] = 6
    rows = {}
    with tempfile.TemporaryDirectory() as td:
        for pin in pins:
            # Resolve the shared parent at its checked location.
            path = Path(td) / (pin + ".cjs")
            code = source(pin, "routes").decode()
            path.write_text(code.replace("'./kraken_rhythm.cjs'", json.dumps(str(parent))))
            cmd = "const g=JSON.parse(require('fs').readFileSync(0,'utf8'));" \
                  "console.log(JSON.stringify(require(process.argv[1]).read(g).plasticity.routes))"
            rows[pin] = json.loads(subprocess.check_output(
                ["node", "-e", cmd, str(path)], input=json.dumps(specimen).encode()))
    assert "sprout" in rows[pins[0]] and "retention" in rows[pins[1]]
    assert "retention" not in rows[pins[0]] and "sprout" not in rows[pins[1]]
    Path("kraken/results/surf-v5/lineage.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    audit()
