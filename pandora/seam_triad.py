"""Use the existing Mendel genome, worker permissions, tissue and checkpoint."""
import json
from pathlib import Path
import subprocess
import sys
import gzip
from mendel import seams
from pandora.seam_births import ROOT, core_command


def run(harness="seam_triad", single=False):
    board = seams.grow(seams.write())
    cmd = core_command("seams")
    prefix, marker, _ = cmd[-1].partition("for await(const line")
    assert marker and "function grow(" in prefix
    cmd[-1] = prefix + "const singleOnly="+json.dumps(single)+";\n" + Path(__file__).with_name(harness+".mjs").read_text(encoding="utf8")
    result = subprocess.run(cmd, cwd=ROOT, input=json.dumps(dict(board=board)),
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    path.parent.mkdir(exist_ok=True, parents=True)
    single = "--single" in sys.argv
    data = run("seam_swap" if "--swap" in sys.argv or single else "seam_triad",single)
    if "--swap" in sys.argv or single:
        path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
        sys.exit()
    path.write_bytes(gzip.compress(json.dumps(data,separators=(",",":")).encode(),mtime=0))
    print(len(data["records"]), "ordered pairs")
