"""Audit the archived first failure independently of the stamp decoder."""
from pathlib import Path
import json

root = Path(__file__).parent / "evidence"
first = json.loads((root / "first.json").read_bytes())
frames = first["history"]
assert frames[:97] == json.loads((root / "first96.json").read_bytes())["history"]
site = first["test"]
print("missing x,y", site % 48, site // 48)
original = set(frames[0]) | {site}
# Word C occupies stamp anchors 36 and 40, within this square.
c = {p for p in original if 36 <= p % 48 <= 44 and 36 <= p // 48 <= 44}
assert len(c) == 24
for t in (96, 192):
    cells = set(frames[t])
    print(t, "original C contacts occupied", len(c & cells),
          "deleted site occupied", site in cells, "missing", len(original - cells),
          "extra", len(cells - original))
rows = [json.loads(s) for s in (root / "results.jsonl").read_text().splitlines()]
print("single deletions", len(rows)-2)
assert [r["test"] for r in rows[2:]] == sorted(c)
for i in (0, 1):
    reads = [r["reads"][i] for r in rows[2:]]
    print(reads[0]["t"], "aligned", [r["word"] for r in reads if r["word"]],
          "delta range", min(r["delta"] for r in reads), max(r["delta"] for r in reads))
