"""Render measured disagreement after a matched lesson sequence."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path("kraken/results/grove-v1")
rows = [r for r in json.loads((root / "carryover.json").read_bytes())
        if "hidden" in r]
navy, ice, fog = "#071925", "#effaff", "#b2c9d5"
mint, orange = "#60ead0", "#ffae70"
im = Image.new("RGB", (720, 1020), navy)
d = ImageDraw.Draw(im)


def label(x, y, msg, size=26, color=ice, bold=False):
    file = "segoeuib.ttf" if bold else "segoeui.ttf"
    font = ImageFont.truetype("C:/Windows/Fonts/" + file, size)
    d.text((x, y), msg, font=font, anchor="lm", fill=color)



h = rows[0]["hidden"]
assert rows[0]["seed"] == 105
label(36, 45, "KRAKEN    /    PRESSURE MEMORY    /    105", 22, mint, True)
label(36, 113, "Same answers. Different futures.", 39, ice, True)
label(36, 183, "Two training histories agree on all 256 choices.", 27)
label(36, 228, "Then both receive the same sequence of lessons.", 26, fog)
label(36, 311, "Unseen choices where they disagree", 29, ice, True)
for point in h["history"]:
    k, n = point["pass"], point["probes"]
    x = 70 + 72*k
    if n:
        d.rounded_rectangle((x-20, 630-3.35*n, x+20, 630), 5, mint)
    label(x-14, 601-3.35*n, str(n), 25, mint, True)
    label(x-8, 661, str(k), 23, fog)
d.line((40, 631, 680, 631), "#4e727c", 2)
label(165, 710, "Shared practice passes", 25, fog)
label(36, 792, "Exchange just one stored pressure", 33, orange, True)
for i, fork in enumerate(h["interventions"]):
    cell = next(x for x in fork["single"] if x["leaf"] == 10)
    assert cell["now"] == 0 and cell["later"][1-i] == 0
label(36, 846, "Swapping leaf 10 leaves every initial choice intact.", 25)
label(36, 891, "It swaps all 73 later disagreements between them.", 25)
label(36, 963, "One selected world   /   193 unseen pairs   /   No steering", 22, fog)
im.save(root / "carryover.png")
