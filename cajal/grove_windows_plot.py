"""Consecutive and spaced visual pulses after contact."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

root = Path("kraken/results/wave-v1")
navy, ice, fog = "#071925", "#effaff", "#b2c9d5"
mint, orange = "#60ead0", "#ffae70"
im = Image.new("RGB", (720, 1120), navy)
d = ImageDraw.Draw(im)


def label(x, y, msg, size=26, color=ice, bold=False, anchor="lm"):
    file = "segoeuib.ttf" if bold else "segoeui.ttf"
    font = ImageFont.truetype("C:/Windows/Fonts/" + file, size)
    d.text((x, y), msg, font=font, anchor=anchor, fill=color)



rows = json.loads((root / "windows1.json").read_bytes())
label(36, 45, "KRAKEN    /    CONTACT TIMING    /    B", 22, mint, True)
label(36, 109, "Which tick changes the hold?", 41, ice, True)
label(36, 171, "Each square shows one 20 ms sample.", 26)
label(36, 216, "Gold marks pressure reaching the eyes.", 25, orange)
label(36, 260, "Green marks contact with the first target.", 25, mint)
for j, mode in enumerate(["sham", "exchange"]):
    y = 328 + 345*j
    label(36, y, ["Positive pressure", "Negative pressure"][j], 28, ice, True)
    label(680, y, "First hold", 21, fog, anchor="rm")
    block = [r for r in rows if r["mode"] == mode and r["onset"] == 114]
    assert len(block) == 7
    for i, r in enumerate(block):
        assert r["valid"] and r["first"] == -1
        z = y + 47 + i*39
        label(36, z, "+".join(map(str, r["ticks"])) or "Off", 23, fog)
        for t, hit in enumerate(r["tape"][r["at"]:r["at"]+30]):
            x = 119 + t*16
            d.rectangle((x, z-6, x+12, z+9), mint if int(hit)&1 else "#203e54")
            if t in r["ticks"]:
                d.rectangle((x, z-13, x+12, z-9), orange)
        label(680, z, str(r["hold"]), 24, ice, anchor="rm")
label(36, 1019, "Onset 114. Traces start at first touch and show", 24, fog)
label(36, 1060, "30 samples. Counts use the full recording.", 24, fog)
im.save(root / "windows.png")
