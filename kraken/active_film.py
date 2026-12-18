"""Render the first two offers at half speed from recorded body coordinates."""
import json, math, subprocess
from pathlib import Path
from functools import lru_cache
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

root=Path('kraken/results/active-v1')
streams=[json.loads((root/name).read_bytes()) for name in ['frames.json','blind-frames.json']]

@lru_cache(None)
def font(n,bold):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',n)

mint='#65eed0'
gold='#ffbc78'
white='#eef9fe'
soft='#a4c6d6'
def frame(t):
    im=Image.new('RGB',(720,1280),'#061322')
    d=ImageDraw.Draw(im)
    def text(x,y,s,n,c=white,b=True):
        d.text((x,y),s,font=font(n,b),fill=c,anchor='lm')
    def dot(p,r,c):
        x,y=p
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    text(32,55,'Two reaches, one swim',42)
    text(34,112,'Half speed   /   offer %d of 2'%(1+t//75),25,soft,False)
    text(576,112,'%5.2f s'%((2*t+2)/50),24)
    for i,stream in enumerate(streams):
        f=stream[t]
        y=416+510*i
        text(32,y-226,['Evolved Kraken','New vision covered'][i],31,[mint,soft][i])
        if f['arm']>=0:
            ids=[str(j+1) for j,on in enumerate(f['contacts']) if on]
            text(455,y-226,('Arm ' if len(ids)==1 else 'Arms ')+' + '.join(ids),26,gold)
        cx,cz=f['center']
        def xy(p):
            return 360+108*(p[0]-cx),y-108*(p[1]-cz)
        for k in range(-4,5):
            for j in range(-2,3):
                x,z=xy((int(cx)+k,int(cz)+j))
                if abs(z-y)<201: dot((x,z),3,'#36556a')
        for idx,arm in enumerate(f['arms']):
            col=gold if f['contacts'][idx] else [mint,'#81afcb'][i]
            pts=[xy(p) for p in arm]
            for k,(a,b) in enumerate(zip(pts,pts[1:])):
                r=7-.6*k
                d.line([a,b],fill='#0e3141',width=int(2*r+4))
                d.line([a,b],fill=col,width=int(2*r))
                dot(a,r,col)
                dot(a,1.8,white)
        a=f['angle']
        x,z=xy(f['center'])
        def local(u,v):
            return x+u*math.cos(a)-v*math.sin(a),z-u*math.sin(a)-v*math.cos(a)
        for radius,c in [(1,'#306079'),(.9,'#5196a7'),(.76,'#70c8c3')]:
            d.polygon([local(-30+51*radius*math.cos(j*.1),30*radius*math.sin(j*.1)) for j in range(64)],fill=c)
        for v in [-17,17]:
            dot(local(0,v),8,white)
            dot(local(2,v),5,'#052736')
        p=xy(f['food'])
        dot(p,14,'#5b3327')
        dot(p,11,'#ff9348')
        dot((p[0]-3,p[1]-3),4,'#ffe9ab')
        d.line((32,y+227,688,y+227),fill='#24435a',width=2)
    text(34,1200,'Orange marks food and touching arms.',26)
    text(34,1244,'Body tracking   /   food moved at 3 seconds',23,soft,False)
    return im

out=root/'reach.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for t in range(300):
    im=frame(t//2)
    proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
assert imageio_ffmpeg.count_frames_and_secs(str(out))==(300,12.0)
