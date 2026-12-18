"""Plot actual forecast errors and gate preferences, independent of grip."""
import sys
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from omission import side

folder=Path(sys.argv[1])
im=Image.new("RGB",(880,1460),"#081929")
d=ImageDraw.Draw(im)
white,mute,mint,amber="#f3fbff","#bdd1de","#73edd0","#ffae73"


def label(x,y,s,size=28,c=white,b=False,anchor="lm"):
    font=ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib" if b else "segoeui")+".ttf",size)
    d.text((x,y),s,font=font,fill=c,anchor=anchor)


def read(name,i):
    return json.loads((folder/f"{name}{i}.json").read_bytes())


label(42,56,"The meal that never came",51,b=True)
label(43,118,"Each spike marks an expected taste that was absent.",30,mute)
label(43,180,"Usual timing",29,mint,True)
label(350,180,"Taste learned 0.4 s later",29,amber,True)
for i in range(3):
    body=read("record",i)
    y=314+i*164
    label(45,y-44,"ABC"[i],37,b=True)
    d.line((115,y,820,y),"#456071",2)
    for r,col in ((body[0],mint),(body[2],amber)):
        events=r["trace"][0]["events"]
        for t,arm,p,err,credit in events:
            x=115+t*5.6
            d.line((x,y,x,y-360*p),col,5)
        t=max(events,key=lambda e:e[2])[0]
        label(115+5.6*t,y-113,f"{t/50:.2f}",25,col,True,"mm")
for t in range(3):
    label(115+t*280,681,f"{t} s",25,mute,False,"mm")
label(42,744,"Which side did he favour?",42,b=True)
label(43,800,"Orange follows the old rule. Mint favours the other side.",28,mute)
for j,(source,title) in enumerate([("probe","No taste or calories"),("ghost","No touch either"),("cut","No touch, learning signal cut")]):
    y=860+j*184
    label(44,y,title,28,b=True)
    for i in range(3):
        panel=read("probe" if j==0 else "ghost",i)
        row=panel[[2,0,1][j]]
        label(44,y+41+i*42,"ABC"[i],24,mute)
        for k,r in enumerate(row["timeline"][:7]):
            x=108+k*104
            v=y+41+i*42
            d.rounded_rectangle((x,v-16,x+94,v+16),7,mint if side(r)=="N" else amber)
label(43,1422,"Seven offers per row. Colour shows a neural signal, not a grip.",25,mute)
im.save(folder/"absence.png")
