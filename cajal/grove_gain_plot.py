"""Plot paired first-contact outcomes with no selected postures."""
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


label(36, 45, "KRAKEN    /    SIGNAL STRENGTH", 22, mint, True)
label(36, 112, "When can a pulse steer a reach?", 39, ice, True)
label(36, 175, "Did both histories reach their predicted sides", 27)
label(36, 215, "first and hold for 25 ticks?", 27)
label(36, 299, "Food onset", 25, fog)
for col, gain in enumerate([4, 8, 16, -16]):
    label(260+115*col, 299, f"×{gain}", 27, fog, True, "mm")
for i in range(3):
    rows = json.loads((root / f"gain{i}.json").read_bytes())
    for j, t in enumerate([114, 124, 134]):
        y = 360 + 159*i + 46*j
        label(40, y, "ABC"[i] if j == 1 else "", 30, ice, True)
        label(111, y, str(t), 24, fog)
        for col, gain in enumerate([4, 8, 16, -16]):
            r = next(r for r in rows if r["onset"] == t and r["gain"] == gain)
            ok = r["reversal"]
            x = 260+115*col
            d.rounded_rectangle((x-49, y-18, x+49, y+18), 6, mint if ok else "#233e51")
            label(x, y, "Yes" if ok else "No", 20, navy if ok else fog, True, "mm")
label(36, 837, "×4 is the original eye gain. ×−16 swaps sides.", 25, fog)
label(36, 883, "With the signal cut, no pair reversed.", 25, fog)
label(36, 931, "One pressure cue, three postures, three timings.", 24, orange)
im.save(root / "gain.png")
