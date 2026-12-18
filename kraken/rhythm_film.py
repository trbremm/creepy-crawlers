"""Render the final eight seconds with a Cajal-selected cell."""
import json, math, subprocess
from pathlib import Path
from functools import lru_cache
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

import numpy as np
import sys
root=Path(sys.argv[1])
load=lambda name:json.loads((root/name).read_bytes())
frames=load('live0-body.json')
live,control=[load(k+'0.json') for k in ['live','noCredit']]
signals=[np.fromfile(root/(k+'0.bin'),dtype='<f8').reshape(-1,256) for k in ['live','noCredit']]
rows=live['eyes'][0]['rows'][180:]
pick=int(np.argmax(np.bincount([r[0][0] for r in rows],minlength=256)))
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
    text(28,48,'Learning from strain',43)
    text(30,104,'Free swim   /   real time',26,soft,False)
    text(551,104,'%5.2f s'%(48+(t+1)/25),27)
    f=frames[t]
    y=371
    def swim():
        cx,cz=f['center']
        def xy(p):
            return 360+110*(p[0]-cx),y-110*(p[1]-cz)
        for k in range(-4,5):
            for j in range(-2,3):
                x,z=xy((int(cx)+k,int(cz)+j))
                if abs(z-y)<201: dot((x,z),3,'#36556a')
        for idx,arm in enumerate(f['arms']):
            col=mint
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
        for point in f['food']:
            p=xy(point)
            if 133<p[1]<610:
                dot(p,9,'#ff9348')
                dot((p[0]-3,p[1]-3),3,'#ffe9ab')
    swim()
    end=2400+(t+1)*2
    text(32,638,'Cajal’s pick    /    lobe %d, cell %d'%(pick//32+1,pick%32),32)
    text(32,687,'Every point is a 20 ms brain sample.',25,soft,False)
    for k,(mode,col) in enumerate([('Learning',mint),('Exploration alone',gold)]):
        y=738+222*k
        data=[live,control][k]
        count=data['stats'][end//50-1]['sat']
        text(32,y,mode,28,col)
        text(383,y,'%d / 256 at limit'%count,26)
        y+=98
        d.line((32,y,682,y),fill='#24435a',width=2)
        pts=[(32+10*j,y-63*v) for j,v in enumerate(signals[k][end-66:end,pick])]
        d.line(pts,fill=col,width=3)
        dot(pts[-1],5,white)
    text(32,1170,'Same cell address in two independent swims.',25,soft,False)
    text(32,1224,'Counts update once per simulated second.',25,soft,False)
    return im

out=root/'rhythm.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for t in range(200):
    im=frame(t)
    proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
assert imageio_ffmpeg.count_frames_and_secs(str(out))==(200,8.0)
