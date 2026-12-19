"""Show all twelve fresh worlds and the native timing control."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path("kraken/results/wave-v1")
navy, ice, fog = "#071925", "#effaff", "#b2c9d5"
mint, orange = "#60ead0", "#ffae70"
im = Image.new("RGB", (720, 980), navy)
d = ImageDraw.Draw(im)


def label(x, y, msg, size=26, color=ice, bold=False, anchor="lm"):
    file = "segoeuib.ttf" if bold else "segoeui.ttf"
    font = ImageFont.truetype("C:/Windows/Fonts/" + file, size)
    d.text((x, y), msg, font=font, anchor=anchor, fill=color)



rows = json.loads((root / "timing.json").read_bytes())
label(36, 45, "KRAKEN    /    TIMING TEST", 22, mint, True)
label(36, 112, "How long does one tick matter?", 40, ice, True)
label(36, 172, "Shift one returning pulse early or late at the", 27)
label(36, 210, "write closest to zero in each new world.", 27)
for x, word in zip([84, 212, 361, 555], ["World", "Now", "Later", "Later vs native"]):
    label(x, 286, word, 23, fog, True, "mm")
for i, row in enumerate(rows):
    q = row["cases"][0]
    assert q["selection"] == "near" and q["corrupt"]
    y = 335 + 39*i
    label(84, y, str(row["seed"]), 23, fog, False, "mm")
    for x, stage in [(212, "now"), (361, "later")]:
        n = q[stage]["distance"]
        if n:
            d.rounded_rectangle((x-47, y-15, x+47, y+15), 6, mint)
        label(x, y, str(n), 21, navy if n else fog, True, "mm")
    a, _, b, _ = q["later"]["fromSham"]
    label(555, y, f"{a}  /  {b}", 22, orange if a+b else fog, True, "mm")
label(36, 826, "Now and later count disagreements out of 193", 24, ice)
label(36, 862, "unseen pairs between early and late pulses.", 24, ice)
label(36, 918, "Last column compares each with normal timing", 23, orange)
label(36, 950, "after practice, early first and late second.", 23, orange)
im.save(root / "timing.png")
