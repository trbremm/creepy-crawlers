"""Materialize the flight toy runtime for isolated assembly trials."""
from pathlib import Path
import shutil
import sys

here = Path(__file__).resolve().parent
source = here.parents[1] / "docs" / "fly"
dest = Path(sys.argv[1])
dest.mkdir(parents=True, exist_ok=True)
html = (source / "index.html").read_text(encoding="utf-8")
runtime = html[html.index("const P = window.FLY_PARTS"):html.index("// ---------------------------------------------------------------- world")]
loader = """const window = {};
const {Adder,Sparse} = require('./adder.js');
const fs = require('node:fs'), path = require('node:path');
for (const f of ['fly_parts.js','fly_calib.js']) {
  new Function('window',fs.readFileSync(path.join(__dirname,f),'utf8'))(window);
}
"""
(dest / "body.cjs").write_text(loader + runtime + "\nmodule.exports={Fly,Brain,DT,heading,mv};", encoding="utf-8")
for name in ("fly_parts.js", "fly_calib.js", "adder.js"):
    shutil.copyfile(source / name, dest / name)
for name in ("arena.cjs", "API.md", "dev.json"):
    shutil.copyfile(here / name, dest / name)
