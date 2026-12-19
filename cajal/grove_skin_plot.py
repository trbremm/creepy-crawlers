"""Plot two equal simulated contacts at the actual sensory port."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path("kraken/results/skin-v1")
navy, ice, fog = "#071925", "#effaff", "#b2c9d5"
mint, orange = "#60ead0", "#ffae70"
im = Image.new("RGB", (720, 980), navy)
d = ImageDraw.Draw(im)


def label(x, y, msg, size=26, color=ice, bold=False, anchor="lm"):
    file = "segoeuib.ttf" if bold else "segoeui.ttf"
    font = ImageFont.truetype("C:/Windows/Fonts/" + file, size)
    d.text((x, y), msg, font=font, anchor=anchor, fill=color)



panels = [json.loads((root / f"skin{i}.json").read_bytes()) for i in range(3)]
label(36, 44, "KRAKEN    /    CAJAL    /    TOUCH", 22, mint, True)
label(36, 110, "One touch, one signal", 46, ice, True)
label(36, 177, "Two 18 ms contacts. The second started", 27)
label(36, 215, "2 ms later, between the brain’s ticks.", 27)
for i, (k, shift) in enumerate([(0, -.0001), (2, .0001)]):
    rows = {r["mode"]: r for r in panels[k]["rows"] if r["shift"] == shift}
    y = 282+i*283
    label(36, y, ["A   Touch starts at a tick", "B   Touch starts between ticks"][i], 27, ice, True)
    for j in range(13):
        x = 60+50*j
        hit = rows["intact"]["solves"][49+j] == "1"
        d.ellipse((x-12,y+36,x+12,y+60),fill=mint if hit else "#294354")
        if j in (1,11):
            d.ellipse((x-18,y+30,x+18,y+66),outline=ice,width=3)
    for j, (mode, msg) in enumerate([("old","Original"), ("open","Trace alone"), ("intact","Trace with inhibition")]):
        v = y+104+j*45
        label(36, v, msg, 24, fog if j < 2 else ice, j == 2)
        r = rows[mode]["tip"]
        ts = [f"{t*20}" for t in (5,6) if r[t] == "1"]
        text = " + ".join(ts)+" ms" if ts else "Missed"
        label(677, v, text, 25, mint if len(ts) == 1 else orange, True, "rm")
label(36, 832, "Dots show contact every 2 ms. Rings mark", 24, fog)
label(36, 866, "sensory reads at 100 and 120 ms.", 24, fog)
label(36, 932, "300 single-touch tests passed out of 300.", 26, mint, True)
assert panels[0]["scores"]["intact"]["exact"] == 300
im.save(root / "touch.png")
