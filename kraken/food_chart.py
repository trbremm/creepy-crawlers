"""Plot stored energy after each lean offer, with no interpolation after exhaustion."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

root=Path(sys.argv[1])
im=Image.new("RGB",(900,1140),"#071929")
d=ImageDraw.Draw(im)
white,mint,orange,grey="#edf8ff","#61efd0","#ffaf78","#b2c7d7"


def text(x,y,s,n=26,c=white,b=False,anchor="lm"):
    font=ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib" if b else "segoeui")+".ttf",n)
    d.text((x,y),s,font=font,fill=c,anchor=anchor)


text(43,65,"Can he keep feeding himself?",46,white,True)
text(45,133,"Small pellets   /   rule changes every eight offers",30,grey)
text(45,199,"Learning from taste",28,mint,True)
text(447,199,"Learning frozen",28,orange,True)
for i in range(3):
    y=300+i*262
    text(44,y-35,"Swim "+chr(65+i),27,white,True)
    for k in range(8):
        if k%2:d.rectangle((100+k*94,y,100+(k+1)*94,y+168),fill="#102a40")
    for value in (0,.5,1):
        v=y+168*(1-value)
        d.line((100,v,852,v),fill="#345269",width=2)
        text(88,v,str(int(100*value))+"%",20,grey,anchor="rm")
    for mode,c in (("frozen",orange),("live",mint)):
        rec=json.loads((root/f"long-{mode}{i}.json").read_bytes())
        energy=[rec["initial"]]+[r["end"] for r in rec["timeline"]]
        points=[(100+752*j/64,y+168*(1-e)) for j,e in enumerate(energy)]
        d.line(points,fill=c,width=5,joint="curve")
        x,v=points[-1]
        d.ellipse((x-7,v-7,x+7,v+7),fill=c)
    if i==2:
        for j in range(0,65,8):
            text(100+752*j/64,y+203,str(j),23,grey,anchor="mm")
text(44,1090,"Energy after each offer. Lines end at exhaustion or offer 64.",26,grey)
im.save(root/"reserves.png")
