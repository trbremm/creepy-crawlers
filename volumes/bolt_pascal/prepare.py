"""Materialize only the pinned simulation sources under this experiment."""
from pathlib import Path
from subprocess import check_output

HERE = Path(__file__).resolve().parent
REV = "99e4e9e9d11b1e4472e054f47658c811a1f83b2e"
FILES = """
cns/planar.cjs cns/BOLT.md docs/bolt/echo-pilot.js docs/bolt/echo-arena.js
docs/bolt/echo.js docs/bolt/twin.js docs/bolt/tapear.js docs/bolt/echo-weights.js
docs/bolt/knock-weights.js docs/arena/parts.js docs/decide/brain.js
docs/decide/decide_parts.js docs/style/effortcell.js docs/style/effortcell_parts.js
""".split()
for name in FILES:
    data = check_output(["git","show",f"{REV}:{name}"],cwd=HERE.parents[1])
    target = HERE/"snapshot"/name
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():
        if target.read_bytes()!=data:
            raise RuntimeError(f"Unexpected local edit in {target}")
    else:
        with target.open("xb") as f:
            f.write(data)
print("Verified",len(FILES),"files at",REV)
