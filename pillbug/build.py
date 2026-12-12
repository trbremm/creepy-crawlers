"""Export the walk/web/sim.js Crawler and its helpers for the Pages toy."""

from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / "walk/web/sim.js").read_text(encoding="utf-8")
start = source.index("const C =")
end = source.index("// Millipede:")
out = root / "docs/pillbug/crawler.mjs"
out.write_text(
    "// Generated from walk/web/sim.js by pillbug/build.py.\n"
    + source[start:end]
    + "export { C, Crawler };\n",
    encoding="utf-8",
    newline="\n",
)
