"""Plot contact loss under an identical one-tick motor replay."""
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



label(36, 45, "KRAKEN    /    TIMING AND TOUCH", 22, mint, True)
label(36, 111, "The same command, 20 ms later", 39, ice, True)
label(36, 178, "We replayed one 20 ms motor command with", 27)
label(36, 217, "tip adhesion off. Only its timing changed.", 27)
base = json.loads((root / "mechanics1.json").read_bytes())
fresh = json.loads((root / "angles1.json").read_bytes())
label(36, 285, "Time from first sampled touch to contact loss", 25, fog)
for i, (age, r) in enumerate([(r["age"], r) for r in base if r["onset"] == 112 and r["mode"] == "fixedTip"]):
    t = r["solves"].index("0")*2
    y = 353+i*93
    color = mint if t > 100 else orange
    label(36, y, f"Command starts at {(age-1)*20} ms", 25, ice, True)
    label(675, y, f"{t} ms", 27, color, True, "rm")
    d.rectangle((36,y+27,675,y+42), "#233e51")
    d.rectangle((36,y+27,36+round(.64*t),y+42), color)
label(36, 636, "A tiny shift in target angle changed the pattern.", 26, ice, True)
for i, shift in enumerate([-.0001,.0001]):
    y = 700 + i*55
    label(36, y, f"{shift:+.4f} rad", 24, fog)
    for r in fresh:
        if r["mode"] == "fixedTip" and r["shift"] == shift:
            t = r["solves"].index("0")*2
            label(285+151*(r["age"]-1),y,f"{t} ms",25,mint if t > 100 else orange,True,"mm")
for i in range(3):
    label(285+151*i,807,f"at {20*i} ms",22,fog,False,"mm")
label(36, 883, "With adhesion restored, all three original holds", 24)
label(36, 923, "lasted over 900 ms. One simulated posture.", 24)
im.save(root / "mechanics.png")

im = Image.new("RGB", (720, 980), navy)
d = ImageDraw.Draw(im)
clock = json.loads((root / "clock1.json").read_bytes())
label(36, 45, "KRAKEN    /    TWO CLOCKS", 22, mint, True)
label(36, 111, "A touch between ticks", 47, ice, True)
label(36, 179, "Two contacts lasted 18 ms each. Only one", 27)
label(36, 217, "reached the tip’s touch sensor.", 27)
label(36, 283, "The same tip command ran from 100 to 120 ms.", 24, fog)
for i, shift in enumerate([-.0001,.0001]):
    r = next(r for r in clock if r["shift"] == shift and r.get("tick") == 5)
    y = 357 + i*222
    sensed = r["sensory"][5] == "1"
    label(36, y, f"Target angle {1.14+shift:.4f} rad", 25, ice, True)
    label(677, y, "Detected" if sensed else "Missed", 26, mint if sensed else orange, True, "rm")
    for j in range(13):
        x = 60+50*j
        hit = r["tipSolves"][49+j] == "1"
        if j in (1,11):
            d.line((x,y+34,x,y+116),fill=fog,width=2)
            label(x,y+143,f"{98+j*2} ms",22,fog,False,"mm")
        d.ellipse((x-15,y+59,x+15,y+89),fill=mint if hit else "#294354")
        if j in (1,11):
            d.ellipse((x-21,y+53,x+21,y+95),outline=ice,width=3)
label(36, 790, "Green dots show contact every 2 ms.", 26, mint, True)
label(36, 835, "White rings mark the 20 ms sensory clock.", 26)
label(36, 899, "A 2 ms shift put all nine contact readings", 25, fog)
label(36, 936, "between samples in this simulated replay.", 25, fog)
im.save(root / "clock.png")
