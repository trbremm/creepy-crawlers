"""Silent portrait film of a recorded version 8 feeding run."""
import json
from pathlib import Path
import math
import sys
import subprocess
from functools import lru_cache
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

root=Path(sys.argv[1])
movie=json.loads((root/"film.json").read_bytes())
data=movie["result"]
assert data==json.loads((root/"live0.json").read_bytes())
frames=movie["frames"]
assert len(frames)==1446
mint,orange,white,grey="#61efd0","#ffae70","#f0f7ff","#a3c4d6"


@lru_cache(None)
def font(size,bold):
    return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib" if bold else "segoeui")+".ttf",size)


def draw(f):
    im=Image.new("RGB",(640,1040),"#071929")
    d=ImageDraw.Draw(im)
    def text(x,y,s,n,c=white,bold=False):
        d.text((x,y),s,font=font(n,bold),fill=c,anchor="lm")
    def dot(p,r,c):
        x,y=p
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    t=f["t"]
    k=(t-1)//241
    row=data["timeline"][k]
    age=t-241*k-1
    text(32,45,"Eating by touch",42,white,True)
    text(33,101,"Season %d   /   offer %02d of 24"%(k//8+1,k+1),26,grey)
    text(492,101,"%.1f s"%(t/50),24,grey)
    result=row["result"] if row.get("at",999)<=age-124 else "-"
    status={"x":"Bitter shell","+":"Food absorbed","=":"Tie"}.get(result,
        "Listening" if age<124 else "Reaching" if age<230 else "No grip")
    color=orange if result=="x" else mint if result=="+" else white
    text(32,161,status,29,color,True)
    text(430,161,"%d meals"%f["meals"],29,white,True)
    cx,cz=f["center"]
    def xy(p):
        return 320+134*(p[0]-cx),493-134*(p[1]-cz)
    for i in range(-3,4):
        for j in range(-3,4):
            q=xy((int(cx)+i,int(cz)+j))
            if 211<q[1]<774:dot(q,2,"#33536a")
    angle=f["angle"]
    def local(u,v):
        return (320+u*math.cos(angle)-v*math.sin(angle),493-u*math.sin(angle)-v*math.cos(angle))
    for arm in f["arms"]:
        pts=list(map(xy,arm))
        for j,(a,b) in enumerate(zip(pts,pts[1:])):
            r=8-.65*j
            d.line([a,b],fill=mint,width=int(2*r))
            dot(a,r,mint)
            dot(a,2,white)
    for radius,c in [(1,"#35668b"),(.87,"#5baeb5"),(.73,"#85ddd0")]:
        d.polygon([local(-38+60*radius*math.cos(j*.1),36*radius*math.sin(j*.1)) for j in range(64)],fill=c)
    for z in (-18,18):
        dot(local(0,z),10,white)
        dot(local(3,z),6,"#062233")
    for p in f["food"]:
        dot(xy(p),13,orange)
        u,v=xy(p)
        dot((u-3,v-3),4,white)
    text(32,804,"Energy",25,grey)
    text(510,804,"%.1f%%"%(100*f["energy"]),26,white,True)
    d.rounded_rectangle((32,839,608,859),8,fill="#2c485b")
    d.rounded_rectangle((32,839,32+576*f["energy"],859),8,fill=mint)
    for i,x in enumerate(data["timeline"]):
        col="#29485c"
        if i<k or (i==k and result!="-"):
            col={"+":mint,"x":orange}.get(x["result"],grey)
        u=41+i*23+14*(i//8)
        dot((u,913),8,col)
        if i==k:d.ellipse((u-11,902,u+11,924),outline=white,width=2)
    text(32,971,"Food",22,mint,True)
    text(112,971,"Bitter",22,orange,True)
    text(198,971,"Miss",22,grey,True)
    text(337,971,"4x speed   /   arms only",22,grey)
    return im


proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),"-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","640x1040","-r","25","-i","-","-an","-vcodec","libx264","-threads","2","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(root/"meals.mp4")],stdin=subprocess.PIPE)
for f in frames[1::2]:
    proc.stdin.write(draw(f).tobytes())
proc.stdin.close()
assert proc.wait()==0
assert imageio_ffmpeg.count_frames_and_secs(str(root/"meals.mp4"))[0]==723
