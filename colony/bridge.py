"""Run only the declared Symbiont CLI in a disposable checkout of published files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

REF = '794c5abfbf4e481883ae02f54954d3545f01fdf9'

def measure():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)
        archive = path / "public.zip"
        subprocess.run(["git", "archive", "--format=zip", "-o", str(archive), REF,
                        "symbiont", "volumes/*.py", "basis/*.py", "genome/words.json"],
                       check=True, timeout=60, cwd=subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
        from zipfile import ZipFile
        with ZipFile(archive) as z:
            z.extractall(path)
        def call(*args):
            return subprocess.check_output([sys.executable, "-B", "-m", "symbiont.individual",
                                            "pocket", *args], cwd=d, text=True, timeout=15).strip()
        call("new")
        call("connect", "A")
        call("write", "1", "0")
        def port(x, y, z):
            reply = json.loads(call("read", str(x ^ y), "0"))
            result = int(reply["decision"])
            replies.append([x ^ y, result, reply["steps"]])
            return result | z
        from .consumer import check
        replies = []
        check(port)
        call("disconnect")
        return dict(ref=REF, host='A', write=[1, 0], target_decision_steps=replies)

if __name__ == "__main__":
    print(json.dumps(measure()))
