"""Plot held-out tactile forecasts across positions and continuations."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path("kraken/results/surf-v5")
navy, ice, fog = "#071925", "#effaff", "#b2c9d5"
mint, orange = "#60ead0", "#ffae70"
im = Image.new("RGB", (720, 980), navy)
d = ImageDraw.Draw(im)


def label(x, y, msg, size=26, color=ice, bold=False, anchor="lm"):
    file = "segoeuib.ttf" if bold else "segoeui.ttf"
    font = ImageFont.truetype("C:/Windows/Fonts/" + file, size)
    d.text((x, y), msg, font=font, anchor=anchor, fill=color)



label(36, 44, "KRAKEN    /    CAJAL    /    TRANSFER", 22, mint, True)
label(36, 110, "One arm learns. Another predicts.", 38, ice, True)
label(36, 170, "Arm 1 felt the lessons. After 128 quiet ticks,", 26)
label(36, 208, "we tested arm 5 at four positions.", 26)
label(36, 275, "Three taps in a single 20 ms sensory interval", 26, fog)
for i, times in enumerate([[1, 4, 7], [1, 3, 7]]):
    y = 340+i*62
    label(36, y, ["Even", "Uneven"][i], 26, ice, True)
    for k in range(10):
        x = 225+48*k
        d.rounded_rectangle((x-17,y-18,x+17,y+18),5,mint if k in times else "#234254")
label(36, 468, "Correct next-segment forecasts", 30, ice, True)
for k, title in enumerate(["Even", "Uneven"]):
    label(435+k*160, 524, title, 24, fog, True, "mm")
for i, (name, title) in enumerate([("linear", "Linear pressure"), ("stream", "Balanced pressure")]):
    rows = json.loads((root / (name+".json")).read_bytes())
    y = 584+i*81
    label(36, y, title, 25, ice, True)
    for k in range(2):
        tests = [t for r in rows if r["n"] == 128 for t in r["triples"] if t["even"] == (k == 0)]
        ok = sum(t["ok"] for t in tests)
        x = 435+k*160
        color = mint if ok == len(tests) else orange
        label(x, y, f"{ok}/{len(tests)}", 28, color, True, "mm")
        d.rectangle((x-62,y+25,x+62,y+30),"#234254")
        if ok:
            d.rectangle((x-62,y+25,x-62+124*ok/len(tests),y+30), color)
label(36, 756, "Same scores at all four positions.", 26, mint, True)
label(36, 810, "35 rhythms × 24 mappings per position.", 25, fog)
label(36, 865, "The pressure cells favor repeated intervals.", 25)
label(36, 904, "Experience determines where the next touch", 25)
label(36, 941, "is expected. These are synthetic trials.", 25)
im.save(root / "transfer.png")

im = Image.new("RGB", (720, 980), navy)
d = ImageDraw.Draw(im)
label(36, 44, "KRAKEN    /    CAJAL    /    ACTION", 22, mint, True)
label(36, 108, "Practice changed which joint", 42, ice, True)
label(36, 158, "responded most", 42, ice, True)
label(36, 229, "The forecast was right in all 108 trials at", 26)
label(36, 266, "each training level. Did the largest torque", 26)
label(36, 303, "change reach the predicted joint?", 26)
for i, (n, name, msg) in enumerate([
    (4, "practice", "4 examples per outcome"),
    (4, "match", "Same pattern at the practiced strength"),
    (128, "practice", "128 examples per outcome"),
    (128, "match", "Same pattern at the early strength"),
]):
    records = [r for j in range(3) for r in json.loads((root / f"{name}{j}.json").read_bytes())
               if r["rounds"] == n and not r["isolateSurf"]]
    hits = sum(r["motor"] for r in records)
    assert len(records) == 108
    y = 389+95*i+(28 if i >= 2 else 0)
    color = orange if n == 4 else mint
    label(36, y, msg, 24, ice if i%2 == 0 else fog, i%2 == 0)
    label(677, y, f"{hits}/108", 27, color, True, "rm")
    d.rounded_rectangle((36,y+27,677,y+49),7,"#294354")
    d.rounded_rectangle((36,y+27,36+641*hits/108,y+49),7,color)
label(36, 838, "Matched signal strength across eight pressure", 24, fog)
label(36, 875, "outputs. Three postures and three read times.", 24, fog)
label(36, 934, "Simulated movement. No catch test here.", 25, ice, True)
im.save(root / "action.png")
