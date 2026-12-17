"""Run from repo root with Python, Pillow, imageio-ffmpeg, Windows fonts and Node 22."""
import json, math, sys, tempfile, subprocess, random
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

root=Path('cajal')
eyes=json.loads((root/'swim-first.json').read_bytes())['evidence']
with tempfile.TemporaryDirectory() as tmp:
    cache=Path(tmp)/'swim.json'
    subprocess.run(['node','cajal/watch-film.mjs',str(cache)],check=True)
    F=json.loads(cache.read_bytes())
W,H=720,1280
white='#ecf8f6'; soft='#9fbac8'; mint='#68f3d7'; gold='#ffb969'; coral='#ff8a64'
@lru_cache(None)
def font(n,b=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if b else 'segoeui')+'.ttf',n)
bg=Image.new('RGB',(W,H),'#061322')
d=ImageDraw.Draw(bg)
for y in range(H):
    a=math.exp(-((y-235)/188)**2)
    d.line((0,y,W,y),fill=(6,int(18+25*a),int(32+27*a)))
for y in [414,894]:
    d.line((34,y,686,y),fill='#284154',width=2)
rng=random.Random(67)
dust=[(rng.randrange(720),rng.randrange(90,398),rng.randrange(1,3)) for _ in range(96)]
def color(x,alpha=1):
    base=(12,32,49)
    end=(83,255,225) if x>0 else (255,139,92)
    return tuple(int(a+(b-a)*alpha) for a,b in zip(base,end))
def frame(t):
    f=F[t]; im=bg.copy(); d=ImageDraw.Draw(im)
    def txt(x,y,s,n=23,c=white,b=False,anchor='lm'):
        d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)
    def ball(x,y,r,c):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    txt(34,42,'KRAKEN',34,white,True)
    txt(196,45,'/   FREE SWIM',21,mint,True)
    txt(685,43,('%05.2f s'%((t+1)/50)),28,white,True,'rm')
    post=t>=2400
    picks=[e['top'] if post else e['rows'][t//10][0][0] for e in eyes]
    txt(684,79,'REAL TIME',18,soft,True,'rm')
    cx,cz=f['center']; scale=78
    def xy(p):
        return (int(282+scale*(p[0]-cx)),int(235-scale*(p[1]-cz)))
    for x,y,r in dust:
        ball((x-cx*scale)%720,90+(y-90+cz*scale)%308,r,'#23505c')
    for p in f['food']:
        x,y=xy(p)
        if 110<y<355:
            ball(x,y,7,'#785733');ball(x,y,4,gold)
    angle=f['angle']
    ca,sa=math.cos(angle),math.sin(angle)
    def local(x,z):
        return (282+x*ca-z*sa,235-x*sa-z*ca)
    for k in range(14):
        pt=local(-71-k*9,math.sin(t*.27-k*.4)*(2+k*.35))
        jet=F[max(t-k,0)]['jet']
        ball(*pt,1+jet*6,color(1,.08+.56*jet*(1-k/15)))
    for i,arm in enumerate(f['arms']):
        pts=list(map(xy,arm))
        for j,(p,q) in enumerate(zip(pts,pts[1:])):
            r=8-.76*j
            col=mint if i in [a//32 for a in picks] else ['#478da7','#67b4ba','#85c8c0'][i%3]
            d.line([p,q],fill='#0a263b',width=int(2*r+4))
            d.line([p,q],fill=col,width=int(2*r))
            ball(*p,r,col)
            ball(*p,1.9,'#def9ef')
        ball(*pts[-1],3,mint if i in [a//32 for a in picks] else white)

    for k,col in [(1,'#306079'),(.91,'#5196a7'),(.76,'#70c8c3')]:
        d.polygon([local(-24+45*k*math.cos(j*.1),26*k*math.sin(j*.1)) for j in range(64)],fill=col)
    for z in [-15,15]:
        ball(*local(-1,z),8,'#d7f0db');ball(*local(1,z),5,'#072338')
    txt(35,386,'Mint arms show the lobes under observation',22,mint)
    txt(34,453,'Three observers, 256 cells',34,white,True)
    txt(34,497,'Later recording of their favourites' if post else
        'Learning where to look' if t<1800 else 'Choosing without feedback',25,soft)
    for i,x in enumerate(f['v']):
        a,k=divmod(i,32)
        px,py=85+k*18.7,569+a*38
        if k==0:txt(38,py,str(a+1),22,soft,True)
        ball(px,py,7,color(x,.13+.87*abs(x)))
        if i in picks:d.ellipse((px-11,py-11,px+11,py+11),outline=white,width=3)
    txt(35,936,'The pulse keeps going' if post else 'Where each Cajal is looking',30,white,True)
    for j,(e,i) in enumerate(zip(eyes,picks)):
        y=1008+78*j
        txt(36,y,str(e['seed']),23,soft,True)
        txt(98,y,'Arm %d    cell %02d'%(i//32+1,i%32),25,white,True)
        if post:
            start=max(2400,t-99)
            pts=[(676-(t-k)*3.58,y-29*F[k]['v'][i]) for k in range(start,t+1)]
            if len(pts)>1:d.line(pts,fill=mint,width=3)
        else:
            for n in range(max(0,t//10-33),t//10+1):
                a=e['rows'][n][0][0]//32
                ball(669-10*(t//10-n),y-27+8*a,4,mint if n==t//10 else soft)
    txt(34,1241,'Two seconds of signal history' if post else 'Dots track arm choices over time',22,soft)
    return im

out=root/'watch.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for start,end in [(0,300),(1800,2200),(2400,2700)]:
    for t in range(start,end,2):
        im=frame(t)
        if t==2598:im.save(root/'watch-still.png')
        proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
