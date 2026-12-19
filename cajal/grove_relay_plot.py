"""Trace matched pressure histories to the shared challenge."""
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




case = json.loads((root / "relay.json").read_bytes())[0]["cases"][0]
source = next(x["samples"] for x in case["active"] if x["lesson"] == 11)
swap = [x for x in case["interventions"] if x["mode"] == "sign"]
base = [x for x in case["interventions"] if x["mode"] == "selfFrozen"]
assert [x["after"] for x in swap] == [[11, 0], [0, 11]]
label(36, 44, "KRAKEN    /    WORLD 203", 23, mint, True)
label(36, 111, "Where did the memory go?", 44, ice, True)
label(36, 175, "At lesson 5 one pulse reached right port 4", 26)
label(36, 216, "one tick early or one tick late.", 26)
for x, msg in [(422, "Early"), (597, "Late")]:
    label(x, 286, msg, 26, fog, True, "mm")


def row(y, text, values):
    label(36, y, text, 25, fog)
    for x, v in zip((422, 597), values):
        label(x, y, f"{v:+.3f}", 31, mint if v>0 else orange, True, "mm")


label(36, 350, "11    Right 4 meets left 3", 29, ice, True)
for i, (name, key) in enumerate([("Right 4 pressure","source"),("Right echo","echo"),
                                ("Wave to left 3","incoming"),("New left 3 pressure","after")]):
    row(411+58*i, name, [x[key] for x in source])
label(36, 670, "141    All 256 binary choices agree", 29, ice, True)
row(732, "Left 3 pressure", [x["memory"][0] for x in base])
label(36, 819, "New lesson    Both receive negative feedback", 27, ice, True)
row(881, "Left 3 pressure", [x["memory"][1] for x in base])
label(36, 959, "11 unseen choices split.", 32, ice, True)
label(36, 1024, "Swapping only the echo sign at lesson 11", 26, mint)
label(36, 1066, "exchanged those 11 future choices.", 26, mint)
im.save(root / "relay.png")
