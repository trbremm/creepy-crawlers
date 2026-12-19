"""Plot strict reciprocal echo transfers in all prospective trials."""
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



label(36, 45, "KRAKEN    /    PRESSURE MEMORY", 22, mint, True)
label(36, 110, "Same answers. Different pasts.", 41, ice, True)
label(36, 176, "Can one more lesson reveal a timing difference", 26)
label(36, 215, "that was invisible across all 256 choices?", 26)
label(36, 274, "Each column is one world. Lit squares passed", 24, fog)
label(36, 308, "when swapping the echo swapped later answers.", 24, fog)
for i, (name, title) in enumerate([
    ("opposition", "501–524    /    Strongest partner"),
    ("repeat-strong", "601–624    /    Strongest partner"),
    ("repeat-first", "601–624    /    First available partner"),
]):
    rows = json.loads((root / (name + ".json")).read_bytes())
    y = 375 + 165*i
    label(36, y, title, 25, ice, True)
    for j, (key, cond, msg) in enumerate([
        ("immediate", "negative", "Negative now"),
        ("immediate", "positive", "Positive now"),
        ("cases", "negative", "Negative later"),
    ]):
        v = y + 42 + j*33
        color = orange if j == 2 else mint
        label(36, v, msg, 22, fog)
        passed = [w[key][0][cond]["sign"]["strict"] for w in rows]
        for k, ok in enumerate(passed):
            x = 213 + k*17
            d.rounded_rectangle((x, v-10, x+13, v+10), 3, color if ok else "#233e51")
        label(676, v, str(sum(passed)), 24, color, True, "rm")
label(36, 856, "Later means after all 141 practice trials.", 24, orange)
label(36, 901, "These pulses were imposed. The last two panels", 23, fog)
label(36, 936, "reuse the same worlds with different cue rules.", 23, fog)
im.save(root / "opposition.png")
