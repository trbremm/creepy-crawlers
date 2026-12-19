"""Plot matched changes on common held-out pressure probes."""
import json
from pathlib import Path

root = Path("kraken/results/grove-v1")
rows = json.loads((root / "cycles.json").read_bytes())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="780">',
       '<rect width="100%" height="100%" fill="#061826"/>',
       '<g font-family="Segoe UI, sans-serif" fill="#ecf8ff">']
mint, amber = "#65efd2", "#ffb174"


def label(x, y, value, size=23, color="#ecf8ff"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')


label(35, 54, "KRAKEN   /   PRESSURE MEMORY", 22, mint)
label(35, 116, "Can one bad lesson be repaired?", 35)
label(35, 163, "After eight passes with a persistent false link", 23)
label(35, 221, "New errors", 22, amber)
label(305, 221, "Errors fixed", 22, mint)
for j, (kind, rev, name) in enumerate([
    ("within", False, "16 examples within groups"),
    ("repeated", False, "One crossing repeated 16 times"),
    ("distributed", False, "16 different crossings, forward order"),
    ("distributed", True, "Same lessons in reverse order")
]):
    group = [r for r in rows if r["corrupt"] and r["kind"] == kind and r["reverse"] == rev]
    assert len(group) == 3
    fixed = sum(r["counts"][0] - r["history"][-1]["errors"][0] for r in group)
    lost = sum(r["history"][-1]["errors"][1] for r in group)
    y = 282 + 105*j
    label(35, y, name, 25)
    for x, n, c in [(235-1.85*lost, lost, amber), (235, fixed, mint)]:
        svg.append(f'<rect x="{x}" y="{y+17}" width="{1.85*n}" height="28" fill="{c}"/>')
    label(185-1.85*lost, y+41, lost, 23, amber)
    label(246+1.85*fixed, y+41, fixed, 23, mint)
label(35, 697, "339 initially wrong and 240 initially correct.", 22)
label(35, 738, "The false link itself stayed wrong in every run.", 22)
(root / "cycles.svg").write_bytes(("\n".join(svg) + "</g></svg>\n").encode())
