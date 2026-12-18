"""Render the first 16 s of the free swimmer and matched cell samples."""
import json, math, subprocess
from pathlib import Path
from functools import lru_cache
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

import numpy as np
import sys
root=Path(sys.argv[1])
frames=json.loads((root/'film.json').read_bytes())
data=json.loads((root/'run0.json').read_bytes())
x=np.fromfile(root/'tape0.bin',dtype='<f8').reshape(-1,256)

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
    text(28,48,'Where the pulse leaves a trace',38)
    text(30,104,'Free swim   /   real time',26,soft,False)
    text(565,104,'%5.2f s'%((t+1)/25),27)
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
    pick=data['eyes'][0]['rows'][t//5][0][0]
    for k,(label,values,scale) in enumerate([
        ('Cell activity',x[2*t+1],1),
        ('Elastic bend',np.subtract(f['bend'],f['rest']),.75),
        ('Plastic shift',f['rest'],.35)]):
        y=630+181*k
        text(32,y,label,27)
        text(532,y,'+/- %.2f'%scale,23,soft,False)
        for j,v in enumerate(values):
            left=40+20*(j%32)
            top=y+25+15*(j//32)
            color=(245,151,66) if v>0 else (88,181,255)
            a=min(1,abs(v)/scale)
            d.rectangle((left,top,left+17,top+12),fill=tuple(int(b*(1-a)+c*a) for b,c in zip((25,45,63),color)))
            if j==pick:d.rectangle((left-1,top-1,left+18,top+13),outline=white,width=2)
    text(32,1189,'White box    Cajal sampling lobe %d, cell %d'%(pick//32+1,pick%32),25)
    text(32,1238,'8 lobes  /  32 cells each  /  orange +   blue -',24,soft,False)
    return im

out=root/'material.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for t in range(400):
    im=frame(t)
    proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
assert imageio_ffmpeg.count_frames_and_secs(str(out))==(400,16.0)

# Same cell and same samples under three read orders.
im=Image.new('RGB',(800,1070),'#061322')
d=ImageDraw.Draw(im)
def label(x,y,s,n,c=white):
    d.text((x,y),s,font=font(n,True),fill=c,anchor='lm')
label(35,52,'Same signals, different timing',45)
label(36,117,'Lobe 5   /   cell 25   /   fresh tissue replay',30,soft)
label(36,187,'Activity over one second',27,mint)
label(547,187,'Lasting shift',27,gold)
rows=json.loads((root/'timing.json').read_bytes())
for n,(stride,name) in enumerate([(1,'Recorded'),(2,'Every second sample'),(5,'Every fifth sample')]):
    row=next(r for r in rows if r['layout']==0 and r['stride']==stride)
    y=257+232*n
    label(35,y,name,30)
    label(546,y,('%.3f'%row['quartiles'][1]),31,gold)
    y+=91
    d.line([36,y,478,y],fill='#456170',width=2)
    d.line([(36+9*j,y-65*v) for j,v in enumerate(x[-400::stride,153][:50])],fill=mint,width=4)
    d.rectangle((550,y-16,758,y+16),fill='#23394c')
    d.rectangle((550,y-16,550+208*abs(row['quartiles'][1])/.35,y+16),fill=gold)
    label(35,y+88,'Strongest frequency   %.3f Hz'%row['peak'][0],24,soft)
label(35,962,'All 400 samples play once in each eight-second trial.',26)
label(35,1018,'Bars show magnitude across starts (median).',26,soft)
im.save(root/'timing.png')
