"""Plot a paired cell recording. Run against the output of pandora.cajal_decay."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1])
r = json.loads((root / "trace0.json").read_bytes())[3]
assert r["bits"] == 3 and r["world"] == 1
tape = r["trace"]["tape"]
im = Image.new("RGB", (880, 1130), "#081827")
d = ImageDraw.Draw(im)
white, mint, amber, grey = "#edf6fd", "#5fe4cf", "#ffae6e", "#abc2d7"


def label(x, y, s, size=27, c=white, bold=False, anchor="lm"):
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui" + ("b" if bold else "") + ".ttf", size)
    d.text((x, y), s, font=font, fill=c, anchor=anchor)


label(44, 58, "The seventh pulse flips the reach", 43, white, True)
label(45, 122, "Timing A   /   upper lobe 6   /   one recorded miss", 28, grey)
label(47, 199, "Net signal after each pressure pulse", 32, white, True)
for k in range(5):
    y = 561 - k * 72
    d.line((80, y, 826, y), "#698196" if k == 0 else "#233e54", 2)
    label(52, y, str(k), 23, grey)
for j, event in enumerate(tape):
    x = 132 + j * 108
    v = event["driveAfter"]
    y = 561 - 72 * v
    color = mint if v >= 0 else amber
    d.rounded_rectangle((x-30, min(y,561), x+30, max(y,561)+1), radius=4, fill=color)
    label(x, y+23 if v < 0 else y-23, f"{v:.2f}", 24, color, True, "mm")
    label(x, 661, str(j+1), 25, grey, True, "mm")
label(45, 722, "Signal remaining when the food appears", 31, white, True)
for j, name in enumerate(["First clue", "Second clue", "Last clue"]):
    v = sum(t["remaining"] for t in tape[1+2*j:3+2*j])
    y = 795 + j*58
    color = mint if v > 0 else amber
    label(46, y, name)
    label(346, y, f"{v:+.2f}", 30, color, True, "rm")
    d.rounded_rectangle((377,y-12,377+abs(v)*105,y+12),6,fill=color)
d.line((44,960,836,960), "#36556a", 2)
for j, (name,key) in enumerate([("Recorded","original"),("Without fading","full")]):
    v = r["trace"]["variants"][key]["drives"][6]
    x = 45 + 421*j
    label(x,1000,name,26,grey)
    label(x,1065,f"{v:+.2f}   "+("Upper" if v>0 else "Lower"),38,mint if v>0 else amber,True)
im.save(root/"signals.png")
