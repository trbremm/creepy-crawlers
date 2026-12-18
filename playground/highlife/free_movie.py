"""Render two live train runs. Requires Pillow and Node 22."""
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
raw = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else subprocess.check_output(
    ["node", str(HERE / "train_free.cjs"), "live", "frames"])
films = json.loads(raw)
assert [len(f) for f in films] == [481, 481]


def font(size, bold=False):
    for name in (("segoeuib", "DejaVuSans-Bold") if bold else ("segoeui", "DejaVuSans")):
        try:
            return ImageFont.truetype(name+".ttf", size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


title, heading, body = font(27, True), font(20, True), font(17)
white, grey = "#F2F1E9", "#B6C5CE"
events = [99, 195, 291, 387]


def render(t):
    im = Image.new("RGB", (872, 577), "#101921")
    d = ImageDraw.Draw(im)
    d.text((32, 13), "HighLife   /   Four encounters", font=title, fill=white)
    d.text((840, 32), f"Tick  {t:03d} / 480", anchor="rm", font=heading, fill=white)
    d.line((32, 58, 840, 58), fill="#486070", width=2)
    d.line((32, 58, 32+808*t//480, 58), fill=white, width=2)
    for k in events:
        x = 32+808*k//480
        d.ellipse((x-4,54,x+4,62), fill="#FFDC88")
    origin = -t//6-16
    for i, (film, label, color) in enumerate(zip(films, ("Original start", "One extra cell at the start"),
                                                ("#FFBC7C", "#6EE5C1"))):
        x, y = 32+424*i, 110
        d.text((x, 73), label, font=heading, fill=color)
        d.rectangle((x,y,x+384,y+384), fill="#071016", outline="#415765")
        for a,b in film[t]:
            if 0<=a-origin<48 and 0<=b-origin<48:
                u,v = x+(a-origin)*8, y+(b-origin)*8
                d.rectangle((u+1,v+1,u+7,v+7), fill=color)
        if t==0 and i:
            d.ellipse((x+247,y+207,x+273,y+233), outline=white, width=2)
        caption = "Same four gliders launched at tick 0"
        for j,k in enumerate(events):
            if t==k:
                u,v=x+(-3-16*j-origin)*8, y+(-10-16*j-origin)*8
                d.rectangle((u-2,v-2,u+10,v+10), outline="#FFDC88", width=2)
                caption=f"Encounter {j+1}    /    "+("birth" if not i else "birth suppressed")
        if t==480:
            caption="Empty at the target" if not i else "0111 reached the target"
        d.text((x,502), caption, font=body, fill=color)
    d.text((32,540),"Both cameras follow the same diagonal. Cells outside the view continue evolving.",font=body,fill=grey)
    return im


ticks=sorted(set(range(0,481,3)) | {k+i for k in events for i in range(-1,4)})
images=[render(t) for t in ticks]
images[0].save(HERE/"free.gif",save_all=True,append_images=images[1:],loop=0,disposal=1,
               duration=[2300 if t in (0,480) else 850 if t in events else 70 for t in ticks])
