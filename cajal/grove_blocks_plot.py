"""Render measured block effects and a selected, short-lived correction."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path("kraken/results/grove-v1")
rows = [r for r in json.loads((root / "blocks.json").read_bytes())
        if r["corrupt"] and not r["treeBack"] and not r["crossBack"]]
navy, ice, fog = "#071925", "#effaff", "#b2c9d5"
mint, orange = "#60ead0", "#ffae70"
im = Image.new("RGB", (720, 1020), navy)
d = ImageDraw.Draw(im)


def label(x, y, msg, size=26, color=ice, bold=False):
    file = "segoeuib.ttf" if bold else "segoeui.ttf"
    font = ImageFont.truetype("C:/Windows/Fonts/" + file, size)
    d.text((x, y), msg, font=font, anchor="lm", fill=color)


label(36, 44, "KRAKEN    /    PRESSURE MEMORY", 22, mint, True)
label(36, 112, "Same lessons, different order", 43, ice, True)
label(36, 170, "Net errors fixed on 579 unseen pairs after 8 passes", 25, fog)
for i, (key, caption) in enumerate([("after", "Tree first"), ("before", "Crossings first")]):
    group = [r for r in rows if r["placement"] == key]
    net = sum(r["counts"][0]-sum(r["history"][-1]["errors"]) for r in group)
    y = 247 + i*82
    label(36, y, caption, 27)
    d.rounded_rectangle((245, y-18, 245+net*2.3, y+18), 6, mint)
    label(260+net*2.3, y, str(net), 30, mint, True)
label(36, 410, "The false answer briefly corrected itself", 32, ice, True)
label(36, 466, "World 47   /   First pass   /   Output bias removed", 25, fog)
trace = next(r["trace"] for r in rows if r["seed"] == 47 and r.get("trace"))
for i in range(10, 21):
    x = 56+(i-10)*57
    v = trace[i]["noBias"]["diff"]
    c = mint if v > 0 else orange
    d.rectangle((x, 544-v*148 if v > 0 else 544, x+40, 544 if v > 0 else 544-v*148), c)
    label(x+5, 732, str(i), 23, fog)
label(283, 514, "+0.022", 23, mint, True)
label(36, 799, "14   A truthful crossing tips the signal positive.", 26, mint)
label(36, 849, "17   The false lesson pushes it back below zero.", 26, orange)
label(36, 937, "Only one of three worlds showed this reversal.", 25, fog)
label(36, 976, "Each bar measures the bridge after one lesson.", 25, fog)
im.save(root / "blocks.png")
