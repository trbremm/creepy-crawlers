"""Phone-size comparison. Run next to abandon.py after checking both archives."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
from abandon import audit

base, net, strong = map(Path, sys.argv[1:])
taste = audit(base)["late-switch"]
reserve = audit(net, base)["late-switch"]
amplified = audit(strong, base)["late-switch"]
im = Image.new("RGB", (880, 1750), "#081929")
d = ImageDraw.Draw(im)
white, muted, mint, amber = "#f3fbff", "#bdd1de", "#73edd0", "#ffae73"


def label(x, y, s, size=27, color=white, bold=False, anchor="lm"):
    name = "segoeuib" if bold else "segoeui"
    font = ImageFont.truetype(f"C:/Windows/Fonts/{name}.ttf", size)
    d.text((x,y), s, fill=color, font=font, anchor=anchor)


label(42,54,"When the food rule flips",51,bold=True)
label(43,117,"Each row follows one swimmer for eight offers.",31,muted)
for x, color, text in [(44, amber, "Old prediction"), (420, mint, "New prediction")]:
    d.rounded_rectangle((x,165,x+34,199),7,color)
    label(x+48,180,text,29)
label(43,235,"+ meal     × bitter     – no grip     ? no reading",29,muted)
for j,(title,rows) in enumerate([
        ("Original reserve", taste["original"]),
        ("Full reserve", taste["full"]),
        ("Full reserve, double work cost", taste["double"]),
        ("Energy feedback alone, double cost", reserve["double"]),
        ("Stronger energy feedback, double cost", amplified["double"]) ]):
    y=300+j*280
    label(42,y,title,33,white,True)
    label(835,y,"End",26,muted,anchor="rm")
    for i,r in enumerate(rows):
        yy=y+62+65*i
        label(44,yy,"ABC"[i],28,muted,True)
        for t,(gate,result) in enumerate(zip(r["gate"],r["grip"],strict=True)):
            x=126+t*80
            color={"N":mint,"O":amber,"?":muted}[gate]
            d.rounded_rectangle((x-35,yy-28,x+35,yy+28),9,color)
            mark={"x":"×","+":"+","-":"–","=":"="}[result]
            label(x,yy-3,"?" if gate=="?" else mark,37,"#081929",True,"mm")
        label(838,yy,format(r["reserve"],".2f"),30,white,True,"rm")
label(44,1700,"End shows remaining energy. Blank slots follow depletion.",26,muted)
im.save(strong/"switch.png")
