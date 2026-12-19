"""Plot matched command swaps at the third tick after touch."""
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



label(36, 45, "KRAKEN    /    ONE MOTOR COMMAND", 22, mint, True)
label(36, 110, "One sucker let go.", 51, ice, True)
label(36, 180, "Same approach. Same touch. Then one 20 ms", 27)
label(36, 218, "pulse through the eyes silenced tip adhesion.", 27)
rows = json.loads((root / "motor1.json").read_bytes())
cases = [(None, 0, "Eyes uncoupled"), (None, 1, "Pressure pulse"),
         ("tip", 0, "Only tip silenced"), ("tip", 1, "Tip restored"),
         ("others", 0, "All except tip swapped")]
label(36, 290, "First contact duration    /    B at onset 114", 24, fog, True)
for i, (arm, exposed, msg) in enumerate(cases):
    r = next(r for r in rows if r["onset"] == 114 and r["arm"] == arm and r["exposed"] == exposed)
    y = 355 + i*82
    label(36, y, msg, 26, ice, True)
    color = orange if r["hold"] == 3 else mint
    label(677, y, f"{r['hold']*20} ms", 26, color, True, "rm")
    for j in range(46):
        x = 36 + j*14
        on = int(r["tape"][r["at"]+j]) & 1
        d.rounded_rectangle((x, y+24, x+10, y+45), 2, color if on else "#233e51")
label(36, 795, "Each block is one 20 ms sample.", 24, fog)
label(36, 847, "Only one of 128 commands needed swapping.", 26, mint, True)
label(36, 896, "The same tip controlled the first break at three", 24)
label(36, 933, "nearby timings in one simulated posture.", 24)
im.save(root / "motor.png")
