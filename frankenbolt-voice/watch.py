"""View the seven transverse slices and the actual IR output of each live body."""
from pathlib import Path
from functools import lru_cache
import math,json
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg

root=Path(__file__).parent
read=lambda name:json.loads((root/(name+".json")).read_bytes())
rows=read("tissue")
world=read("1701")
g=read("genomes")[0]
ink="#412e23"
pale="#f8efd9"
soft="#dfd0b6"
rust="#ac441c"
teal="#006a70"

@lru_cache(None)
def font(size,family):
    return ImageFont.truetype(family+".ttf",size)


def frame(k):
    im=Image.new("RGB",(1440,900),pale)
    d=ImageDraw.Draw(im)
    def label(x,y,s,size=21,face="segoeui",color=ink,anchor="lm"):
        d.text((x,y),str(s),font=font(size,face),fill=color,anchor=anchor)
    def code(x,y,v,c):
        d.rounded_rectangle((x-40,y-40,x+40,y+40),18,fill=c if v!=None else soft)
        label(x,y,"-" if v is None else v,47,"consolab",pale if v!=None else ink,"mm")
    label(45,53,"From ear to voice",46,"georgiab")
    label(46,111,"SPARK  /  YANG      WORLD 1701     |     ONE FRAME PER 100 ms",20,"consolab")
    label(1385,56,f"{k/10:04.1f} s",40,"consolab",anchor="rm")
    label(1385,109,"Software relay   /   1 tick delay",21,"segoeui",ink,"rm")
    d.line((45,150,1390,150),ink,2)
    for x,s in [(98,"HEARD"),(247,"EAR"),(647,"MIDDLE"),(1045,"EXIT"),(1192,"STRAIN"),(1342,"SENT")]:
        label(x,179,s,19,"consolab",ink,"mm")
    for i,b in enumerate(rows[k]):
        y=321+i*291
        color=(teal,rust)[i]
        label(49,y-86,("Spark","Yang")[i],27,"georgiab",color)
        code(99,y,b["rx"],(rust,teal)[i])
        code(1343,y,b["tx"],color)
        for z in range(7):
            x=191+z*133
            d.rounded_rectangle((x-6,y-61,x+116,y+61),8,outline="#ab987c",width=2)
            for cell,val in enumerate(b["x"][25*z:25*z+25]):
                u=x+22*(cell%5)
                v=y-54+22*(cell//5)
                q=math.tanh(abs(val)*3)
                base=(4,106,114) if val<0 else (184,64,20)
                c=tuple(round(a+q*(m-a)) for a,m in zip((235,222,196),base))
                d.rounded_rectangle((u,v,u+19,v+19),4,c)
            if z==0 and b["rx"] is not None:
                cx,cy=g["ears"][b["rx"]]
                u=x+22*cx
                v=y-54+22*cy
                d.rectangle((u-1,v-1,u+20,v+20),outline=ink,width=3)
                d.rectangle((u+2,v+2,u+17,v+17),outline="white",width=1)
            label(x+55,y+82,z+1,17,"consola",ink,"mm")
        for j,a in enumerate(b["strain"]):
            v=y+24*(j-2)
            d.line((1138,v,1246,v),soft,9)
            d.line((1192,v,1192+52*math.tanh(14*a),v),teal if a<0 else rust,10)
            d.line((1192,v-7,1192,v+7),ink,1)
        label(1343,y+77,"byte "+str(b["byte"]),17,"consola",ink,"mm")
        label(47,y+118,"Sent",17,"segoeui",color)
        for j,r in enumerate(rows[:k+1]):
            s=r[i]["tx"]
            if s!=None:
                u=142+6.85*j
                v=y+132-4*s
                d.rectangle((u,v,u+5,v+3),color)
        d.line((45,y+153,1390,y+153),soft,2)
    for x,c,s in [(52,teal,"Negative"),(226,rust,"Positive")]:
        d.rectangle((x,809,x+24,833),c)
        label(x+34,821,s)
    label(396,821,"Signed displacement in seven 5 by 5 slices. Stronger colour means more motion.")
    label(49,864,"The outline marks the incoming channel. Five opposing contacts load the voice. A dash means silence.",20)
    return im

if __name__=="__main__":
    stream=imageio_ffmpeg.write_frames(str(root/"ear-to-voice.mp4"),(1440,900),fps=10,
        quality=8,codec="libx264",macro_block_size=1,output_params=["-movflags","+faststart","-threads","2"])
    stream.send(None)
    try:
        for i in range(len(rows)):
            stream.send(frame(i).tobytes())
    finally:
        stream.close()
