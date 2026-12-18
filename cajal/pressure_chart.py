"""Plot a measured perturbation from the eight coupled pressure junctions."""
import math
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

folder=Path(sys.argv[1])
live,cut=json.loads((folder/"wave.json").read_bytes())[:2]
im=Image.new("RGB",(900,1280),"#071929")
d=ImageDraw.Draw(im)
white,mute,mint,amber="#f3fbff","#bdd1de","#73edd0","#ffae73"


def label(x,y,s,size=28,c=white,b=False,anchor="lm"):
    font=ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib" if b else "segoeui")+".ttf",size)
    d.text((x,y),s,font=font,fill=c,anchor=anchor)


def ring(x,y,r,values):
    pts=[]
    for i in range(8):
        theta=math.pi*(i-live["origin"])/4-math.pi/2
        pts.append((x+r*math.cos(theta),y+r*math.sin(theta)))
    d.line(pts+[pts[0]],"#3a5b74",5)
    for i,(u,v) in enumerate(pts):
        value=abs(values[i])
        z=max(0,min(1,math.log10(1+value*10000)/4))
        color=tuple(round(a+z*(b-a)) for a,b in zip((22,46,66),(99,255,217)))
        d.ellipse((u-28,v-28,u+28,v+28),color,outline=mint if value>1e-10 else "#49677e",width=3)
        label(u,v-1,str(i),25,"#071929" if z>.53 else white,True,"mm")


label(44,55,"One missed taste, eight lobes",47,white,True)
label(45,116,"Swimmer A   /   pressure replay   /   20 ms per step",29,mute)
label(44,177,"We removed one error signal in lobe "+str(live["origin"])+".",32,white)
label(44,224,"Green shows how much each lobe changed.",30,mint)
for j,t in enumerate((1,2,3,4,5,8)):
    x,y=167+283*(j%3),408+322*(j//3)
    ring(x,y,108,live["delta"][t])
    label(x,y,str(20*t),34,white,True,"mm")
    label(x,y+33,"ms",23,mute,False,"mm")
d.line((44,899,856,899),"#395064",2)
ring(182,1080,110,cut["delta"][5])
label(350,964,"Disconnect the lobes",35,amber,True)
label(350,1022,"At 100 ms only the source",30)
label(350,1069,"still shows a difference.",30)
label(350,1137,"With links, the opposite peak",26,mute)
label(350,1177,f'was {100*live["peak"][(live["origin"]+4)%8]/live["peak"][live["origin"]]:.2f}% of the source peak.',26,mute)
label(44,1242,"Brightness uses a log scale to reveal small changes.",26,mute)
im.save(folder/"wave.png")
