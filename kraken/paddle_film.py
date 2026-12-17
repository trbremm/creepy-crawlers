"""Render the two empty-water runs from paddles.mjs at real time."""
import json, math, subprocess, sys
from pathlib import Path
from functools import lru_cache
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

frames=json.loads(Path(sys.argv[1]).read_bytes())
assert len(frames)==800
result=json.loads(Path('kraken/results/paddle-bench.json').read_bytes())
for n,name in enumerate(['arms','reverse']):
    assert frames[399+400*n]['net']==result[name]['net']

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
    text(32,54,'Swimming without a jet',43)
    text(34,116,'Same arms   /   empty water   /   real time',24,soft,False)
    text(580,116,'%5.2f s'%((t+1)/25),24)
    for i,(name,col) in enumerate([('His own brain',mint),('External test wave',gold)]):
        f=frames[t+400*i]
        y=416+510*i
        text(32,y-214,name,33,col)
        text(505,y-213,'%6.1f cm'%(100*f['net']),30)
        def xy(p):
            return (513+94*p[0],y-94*p[1])
        for k in range(-5,3):
            x,_=xy([k,0])
            d.line([x,y-175,x,y+184],fill='#16354b',width=2)
            for j in [-1,0,1]:
                dot(xy([k,j]),3,'#36556a')
        for arm in f['arms']:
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
        p=xy(f['mass'])
        dot(p,6,'#052736')
        dot(p,4,white)
        d.line((32,y+229,688,y+229),fill='#24435a',width=2)
    text(34,1200,'White dot   /   centre of mass',26)
    text(34,1244,'Grid spacing   /   one metre',23,soft,False)
    return im

out=Path('kraken/results/arms-only.mp4')
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for t in range(400):
    im=frame(t)
    proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
assert imageio_ffmpeg.count_frames_and_secs(str(out))==(400,16.0)
