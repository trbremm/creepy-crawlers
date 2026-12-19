"""Plot the challenge that exposes two matching decision tables."""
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



world = next(w for w in json.loads((root / "erasure.json").read_bytes()) if w["seed"] == 203)
case = world["cases"][0]
lesson = case["detail"]["original"]["alone"][4]
assert case["pairs"][0]["grid"] == 0 and lesson["key"] == [3, 9]
assert lesson["choices"] == [1, 1] and len(lesson["changed"]) == 11
label(36, 46, "KRAKEN    /    HIDDEN MEMORY    /    203", 22, mint, True)
label(36, 112, "All 256 answers matched.", 43, ice, True)
label(36, 176, "A pulse arrived early in one run and late in", 27)
label(36, 218, "the other. After practice, a new lesson", 27)
label(36, 260, "revealed the difference in their choices.", 27)
label(36, 341, "Left memory 3", 31, mint, True)
label(36, 393, "Both chose + on pair (3, 9). Both got − feedback.", 25, fog)
for x, name in [(101, "Pulse"), (331, "Before"), (558, "After")]:
    label(x, 475, name, 25, fog, True, "mm")
for i, name in enumerate(["Early", "Late"]):
    y = 538 + i*74
    label(101, y, name, 30, ice, True, "mm")
    for x, stage in [(331, "before"), (558, "after")]:
        v = lesson[stage][i][0]
        label(x, y, f"{v:+.3f}", 34, mint if v>0 else orange, True, "mm")
label(36, 720, "11 unseen answers split", 38, ice, True)
for k in range(16):
    changed = [3, k] in lesson["changed"]
    x = 35+k*41
    d.rounded_rectangle((x, 779, x+34, 821), 5, orange if changed else "#28445b")
    label(x+17, 849, str(k), 18, fog, False, "mm")
label(36, 918, "Orange marks the affected partners of port 3.", 25, fog)
label(36, 956, "This happened in one of 11 matching worlds.", 24, fog)
im.save(root / "erasure.png")
