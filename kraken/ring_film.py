"""Silent portrait of seed 11. Coordinates from the live tank, colors from telemetry."""
import math, json, sys, random, subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

root=Path(sys.argv[1])
frames,report=[json.loads((root/(name+'.json')).read_bytes()) for name in ('frames','evidence')]
at=report['at']
assert report['seed']==11 and at==316 and report['source']==0
W,H=720,1120
y,x=np.mgrid[:H,:W]
l=np.exp(-((x-310)/390)**2-((y-441)/395)**2)
l*=1+.04*np.sin(x*.027+y*.011+np.cos(y*.024))+.03*np.cos(x*.054+y*.017)
bg=Image.fromarray(np.stack([5+6*l,15+42*l,30+48*l],axis=2).astype('uint8'))
mint='#7ef6df'; amber='#ffbf63'; white='#f4f6ed'; soft='#97b9cc'; pink='#ff8ba5'
rng=random.Random(44)
dust=[(rng.randrange(900),rng.randrange(1080),rng.uniform(.4,2)) for _ in range(225)]
@lru_cache(None)
def font(size,b):
    return ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',size)
def frame(t,phase):
    im=bg.copy()
    d=ImageDraw.Draw(im)
    f=frames[t]
    def label(x,y,s,n,c=white,b=True,anchor='lm'):
        d.text((x,y),s,font=font(n,b),anchor=anchor,fill=c)
    def dot(p,r,c):
        u,v=p;d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    cx,cz=f['center']
    def xy(p):
        return 360+(p[0]-cx)*161,473-(p[1]-cz)*161
    for u,v,r in dust:
        j=(v+cz*160-t*.045*r)%1000
        if 137<j<790:dot(((u-cx*160)%900,j),r,'#38667a' if r>1.3 else '#215065')
    for p in f['food']:
        u,v=xy(p)
        if 150<v<788:
            for r,c in [(14,'#635035'),(11,'#f0823e'),(8,amber),(4,'#fff2bb')]:dot((u,v),r,c)
    def limb(i):
        points=list(map(xy,f['arms'][i]))
        for k in reversed(range(8)):
            a,b=points[k:k+2]
            hit=f['touch'][i][k]
            colors=['#051c2d','#157887','#32b9b8','#79e5d4'] if i else ['#311d38','#ae405a','#f57881','#ffbab0']
            r=13-k*1.14
            for z,c in zip([r+2,r,.73*r,.32*r],colors):
                off=(z-r)*.4
                pts=[(u+off,v+off) for u,v in (a,b)]
                d.line(pts,fill=c,width=int(2*z))
                for p in pts:dot(p,z,c)
            for u in [.22,.68]:
                p=(a[0]*(1-u)+b[0]*u,a[1]*(1-u)+b[1]*u)
                dot(p,r*.31,'#643644' if not i else '#15546a')
                dot(p,r*.19,white)
            if hit:dot(((a[0]+b[0])/2,(a[1]+b[1])/2),5,amber)
        return points[-1]
    for i in range(7,0,-1):limb(i)
    if not phase:tip=limb(0)
    a=f['yaw']
    def body(u,v):
        return (360+u*math.cos(a)-v*math.sin(a),473-u*math.sin(a)-v*math.cos(a))
    for j,c in enumerate(['#082a42','#217c91','#35acae','#56d0c3','#74e1cc']):
        r=1-j*.085
        d.polygon([body(-46-j*2+86*r*math.cos(i*.063),51*r*math.sin(i*.063)+j*2) for i in range(100)],fill=c)
    for i,v in enumerate(f['light']):
        p=body(-53+23*math.cos(i*.785),23*math.sin(i*.785))
        dot(p,5,'#20808c');dot(p,1+min(4,12*v),white)
    for v in [-27,27]:
        p=body(-4,v)
        dot(p,14,'#103a50');dot(p,11,amber)
        d.line([body(-11,v),body(3,v)],fill='#06172a',width=7)
        dot(body(-8,v+4),2.5,white)
    if phase:
        tip=limb(0)
        if t>=at+2:
            for i in (7,1):
                u,v=xy(f['arms'][i][5])
                dot((u,v),17,white)
                label(u,v,str(i+1),21,'#103a50',True,'mm')
        x0,y0=tip
        d.ellipse((x0-20,y0-20,x0+20,y0+20),outline=white,width=2)
    label(35,42,'KRAKEN    /    NERVE RING',20,mint)
    label(685,42,'CAJAL     01',20,soft,True,'rm')
    label(34,99,'A touch that ended' if phase else 'Eight arms, one swim',42)
    d.rectangle((0,799,W,H),fill='#09192c')
    label(34,829,'ARM 1',20,pink)
    label(687,829,'%0.2f s    /    %s'%(t*.02,'slow replay' if phase else 'half speed'),20,soft,False,'rm')
    start=at-10 if phase else t-70
    span=18 if phase else 70
    for y0,name,col in [(885,'Touch',amber),(953,'Signal',pink)]:
        label(34,y0,name,23,col)
        d.line((163,y0,683,y0),fill='#315065',width=2)
        pts=[]
        for j in range(max(start,0),min(t,start+span)+1):
            v=frames[j]
            x0=163+(j-start)*520/span
            val=float(any(v['touch'][0])) if name=='Touch' else v['up'][0]
            y1=y0-val*(23 if name=='Touch' else 41)
            if pts:pts.append((x0,pts[-1][1]))
            pts.append((x0,y1))
        if len(pts)>1:d.line(pts,fill=col,width=4)
        if pts:dot(pts[-1],4,col)
        if phase and name=='Signal' and t>=at:
            px=163+10*520/span
            d.line((px,908,px,981),fill=white,width=1)
            label(px+9,923,'−0.106',20,white)
    if not phase:
        lines=('Follow the coral arm.','Gold marks contact with food.') if t<200 else ('The lower trace shows what the arm','sends back to the nerve ring.')
    elif t<at:
        lines=('The tip briefly loses contact,','touches again, then lets go.')
    elif t<at+2:
        lines=('Two quiet samples. The arm still','expected touch and sent a correction.')
    else:
        lines=('40 ms later, that correction changed','motor signals in both neighboring arms.')
    for j,s in enumerate(lines):label(34,1029+40*j,s,28,white,j==0)
    return im

if __name__=='__main__':
    seq=[(t,False) for t in range(500)]+[(t,True) for t in range(at-10,at+9) for _ in range(52 if t in (at,at+2) else 6)]
    for t,p in [(34,False),(at,True),(at+2,True)]:frame(t,p).save(root/f'view{t}.png')
    if len(sys.argv)>2:
        with subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1120','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE) as proc:
            for t,p in seq:proc.stdin.write(frame(t,p).tobytes())
            proc.stdin.close()
            assert proc.wait()==0
