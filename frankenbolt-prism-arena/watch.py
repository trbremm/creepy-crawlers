"""Silent plot of a saved life. Requires Pillow and imageio-ffmpeg."""
from pathlib import Path
import json, math, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

root=Path(__file__).parent
partners="--partners" in sys.argv
if partners:
    root=root.parent/"frankenbolt-partner-link"
seed=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 1601
rows=json.loads((root/f"{seed}.json").read_bytes())
phase=seed*2.39996323%(2*math.pi)
ink="#493022"
paper="#faf0da"
colors=("#086d70","#b9431a")
sin,cos=math.sin,math.cos


@lru_cache(None)
def font(face,size):
    return ImageFont.truetype(face+".ttf",size)


def xy(p):
    return round(48+1400*p[0]),round(710-1400*p[1])


def frame(k):
    t=k/10
    im=Image.new("RGB",(1280,768),paper)
    d=ImageDraw.Draw(im,"RGBA")
    def label(x,y,s,size=21,face="segoeui",fill=ink,anchor="lm"):
        d.text((x,y),s,font=font(face,size),fill=fill,anchor=anchor)
    def disk(p,r,c,border=None,w=2):
        x,y=xy(p)
        d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=border,width=w)
    label(48,52,"Spark and Yang" if partners else "Prism in a moving arena",40,"georgiab")
    label(48,94,f"ROLLING TWIN    /    WORLD {seed}    /    SOFTWARE RELAY",18,"consolab")
    label(1230,61,f"{t:04.1f} s",34,"consolab",anchor="rm")
    d.rectangle((48,122,916,710),"#f3e2be")
    for x in range(52,916,10):
        for y in range(126,710,10):
            if sin(32*(x-48)/1400)*cos(34*(710-y)/1400)>0:
                d.point((x,y),"#a87d4b")
    for i,p in enumerate([[.31+.25*cos(t+phase),.21+.15*sin(2*t)],
                          [.31+.25*sin(2*t-phase),.21+.15*cos(t+phase)]]):
        for rad in range(142,0,-10):
            disk(p,rad,(255,199,40,22 if sin((4+i)*t+phase)>0 else 4))
        disk(p,6,"#fff9c9","#956611")
    for x in (100,865):
        for y in (190,400,620):
            dx=.23*cos(2*t+phase+8*(710-y)/1400)
            if (t+.1*phase)%2.4<.55:
                dx+=.52*math.copysign(1,sin(1.31*t+phase))
            dy=-.23*sin(1.7*t+phase+7*(x-48)/1400)
            a=math.atan2(dy,dx)
            X=x+55*dx
            Y=y+55*dy
            d.line((x,y,X,Y),"#aa8557",2)
            for sign in (-1,1):
                d.line((X,Y,X-6*cos(a+sign*.55),Y-6*sin(a+sign*.55)),"#aa8557",2)
    d.rectangle((48,122,916,710),outline=ink,width=3)
    for y in (.1,.32):
        disk((.31,y),46,"#765536",ink)
        disk((.31,y),37,None,"#bb9666")
    for i,x in enumerate((.17,.45)):
        d.line((*xy((x,.115)),*xy((x,.305))),"#a98359",3)
        p=(x,.21+.095*sin(2.3*t+phase+i*math.pi))
        disk(p,41,"#d69d46",ink)
        disk(p,31,None,ink)
        disk(p,6,ink)
    for i,b in enumerate(rows[k]["row"]):
        c=colors[i]
        points=[xy(h["row"][i]["p"]) for h in rows[max(k-32,0):k+1]]
        if len(points)>1:
            d.line(points,c,5,joint="curve")
        disk(b["p"],50,c,ink)
        disk(b["p"],43,None,paper)
        x,y=points[-1]
        label(x,y,(("S","Y") if partners else ("B","S"))[i],30,"georgiab",paper,"mm")
        base=162+i*192
        label(955,base,(("Spark","Yang") if partners else ("BOLT","SPRK+"))[i],28,"georgiab",c)
        if partners:
            for j,name in enumerate(("Front","Rear")):
                x=1110+77*j
                label(x,base-22,name,14,anchor="mm")
                rgb=b["led"]
                fill=tuple(min(255,v*8) for v in rgb[j*3:j*3+3]) if rgb else paper
                d.rounded_rectangle((x-30,base-9,x+30,base+15),5,fill=fill,outline=ink)
        for j,key in enumerate(("tx","rx")):
            code=b[key]
            if key=="tx" and code is not None:
                code=code[0]
            y=base+49+42*j
            label(955,y,("Out","In")[j],19)
            for n in range(8):
                x=1018+n*28
                d.rounded_rectangle((x,y-15,x+24,y+15),4,fill=c if n==code else "#efdbb7")
                label(x+12,y,str(n),17,"consolab",paper if n==code else ink,"mm")
        label(955,base+138,f"Speed   {math.hypot(*b['v'])*100:5.1f} cm/s",18,"consola")
    label(955,552,"Last 4 seconds",20,"segoeuib")
    for i in range(2):
        for j,h in enumerate(rows[max(0,k-39):k+1]):
            b=h["row"][i]
            if b["tx"]:
                x=955+7*(39-min(39,k)+j)
                y=620+55*i-b["tx"][0]*6
                d.rectangle((x,y,x+5,y+5),colors[i])
    label(955,707,"Outgoing channel 0 to 7",17)
    label(48,739,"LED colours shown at 8x brightness. Gold discs move on rails. Dots mark drag." if partners else "Gold discs move on rails. Dotted patches increase drag. Arrows show local forcing.",18)
    return im


if __name__=="__main__":
    video=imageio_ffmpeg.write_frames(str(root/f"world-{seed}.mp4"),(1280,768),fps=10,
              codec="libx264",quality=8,output_params=["-movflags","+faststart"])
    video.send(None)
    try:
        for k in range(len(rows)):
            video.send(frame(k).tobytes())
    finally:
        video.close()
