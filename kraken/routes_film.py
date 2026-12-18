"""Render the paired six-pulse choices from the continuous experiment."""
import json, math, subprocess
from pathlib import Path
from functools import lru_cache
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

import numpy as np
import sys
root=Path(sys.argv[1])
tide='--tide' in sys.argv
spectrum='--spectrum' in sys.argv or tide
rows=json.loads((root/('film.json' if spectrum else 'show0.json')).read_bytes())[:2]
if not tide:
    assert rows[0]['before']==rows[1]['before']
if tide:
    assert all(r['first']==r['target'] and r['held']>=25 for r in rows)
elif spectrum:
    assert rows[0]['first']==rows[0]['target']==-rows[1]['first']
else:
    assert all(r['first']==r['target'] and r['held']>=25 for r in rows)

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
    if tide:
        text(30,53,'One tick changes his memory',42)
    elif spectrum:
        text(30,53,'Which rhythm gets through?',42)
    else:
        text(30,53,'One pulse changes the reach',42)
    text(31,113,'Same swimmer   /   same seven pulses' if tide else 'Same pulses   /   same learned contacts' if spectrum else 'Same swimmer   /   quarter speed',26,soft,False)
    text(576,113,'%.2f s'%(t/50),27)
    for i,rec in enumerate(rows):
        f=rec['frames'][t]
        y=453+i*544
        if tide:
            text(32,y-267,('Early','20 ms later')[i],27)
            if t>=rec['delay']:
                text(207,y-267,'%.1f%% left at 0.8 s'%(100*rec['level']**40),24,soft)
        elif spectrum:
            text(32,y-267,('Learned mix','Equal mix')[i],28)
            text(238,y-267,'Goal '+('upper' if rec['target']==1 else 'lower'),25,soft)
        else:
            text(32,y-267,'Second pulse at %d ms'%((6,11)[i]*20),28)
        times=[j for j,q in enumerate(rec['frames']) if q['pulse']]
        scale=4.66 if tide else 5.2 if spectrum else 10.6
        d.line((40,y-218,677,y-218),fill='#305066',width=3)
        for j,tick in enumerate(times):
            u=40+tick*scale
            col=gold if (j%2 if spectrum else j==1) else mint
            dot((u,y-218),10,col if t>=tick else '#577384')
            if 0<=t-tick<5:d.ellipse((u-17,y-235,u+17,y-201),outline=col,width=3)
        if t<(137 if tide else 123 if spectrum else 63):
            u=40+scale*t
            d.line((u,y-238,u,y-199),fill=white,width=3)
        if spectrum:
            if t>=124+rec.get('delay',0)+rec['at']:
                text(465,y-267,'First '+('upper' if rec['first']==1 else 'lower'),25,gold)
        elif any(f['hits']):text(509,y-267,'CONTACT',25,gold)
        y+=10
        cx,cz=f['center']
        def xy(p):
            return 300+108*(p[0]-cx),y-108*(p[1]-cz)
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
        for j,point in enumerate(f['food']):
            p=xy(point)
            if f['hits'][j]:dot(p,18,'#ffecb3')
            dot(p,12,'#ff9048')
            dot((p[0]-3,p[1]-3),3,'#ffe9ab')
        for k,name in enumerate(['Upper','Lower']):
            by=y-80+138*k
            v=f['flow'][[6,1][k]]
            text(548,by,name,25,soft)
            d.rounded_rectangle((548,by+31,680,by+47),7,fill='#1d3e51')
            if v>.01:d.rectangle((548,by+31,548+132*v,by+47),fill=mint)
        d.line((30,y+216,690,y+216),fill='#294558',width=2)
    text(30,1238,'Bars show how much light each route passes.',25,soft,False)
    return im

out=root/('tide.mp4' if tide else 'spectrum.mp4' if spectrum else 'choices.mp4')
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for t in range(480 if tide else 408 if spectrum else 286):
    im=frame(t//2)
    proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
assert imageio_ffmpeg.count_frames_and_secs(str(out))==((480,19.2) if tide else (408,16.32) if spectrum else (286,11.44))
