"""Exercise the actual writer with the rule, prior teacher and old readers absent."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Erasure(unittest.TestCase):
    def test_isolated_fit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("erasure/examples.json", "erasure/freeze.py", "erasure/projection.py",
                         "playground/highlife/readout.py", "playground/highlife/brain.js",
                         "playground/highlife/bench.cjs", "volumes/genome_colonies.cjs",
                         "volumes/genome_foragers.cjs"):
                (root/name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT/name, root/name)
            prior = Path("volumes/hive_ca/brains.json")
            grammar = Path("volumes/results/genome_colonies.json")
            rows = json.loads((ROOT/prior).read_text(encoding="utf8"))
            g = next(r["brain"]["g"] for r in rows if r["seed"] == 11 and r["rule"] == "highlife")
            for path, obj in [(prior, [dict(seed=11, rule="highlife", brain=dict(g=g))]),
                              (grammar, dict(grammar=json.loads((ROOT/grammar).read_text(encoding="utf8"))["grammar"]))]:
                (root/path).parent.mkdir(parents=True, exist_ok=True)
                (root/path).write_text(json.dumps(obj), encoding="utf8")
            subprocess.run([sys.executable, "-m", "erasure.freeze"], cwd=root, check=True)
            # BLAS implementations may produce slightly different coefficients.
            subprocess.run(["node", "-e", """
                require('./playground/highlife/brain.js');
                require('./erasure/player.js');
                const b = HighBrain.create(11, ErasurePlayer);
                for(let i=0;i<512;i++){
                  const patch = Array.from({length:9},(_,j)=>(i>>j)&1);
                  const n = patch.reduce((x,y)=>x+y)-patch[4];
                  const target = +(n===3 || n===(patch[4]?2:6));
                  if(b.predict(patch)!==target) throw Error('Mismatch on '+i);
                }
            """], cwd=root, check=True)


if __name__ == "__main__":
    unittest.main()
