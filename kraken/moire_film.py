"""Silent rendering of actual sampled MuJoCo coordinates. No tweening."""
import sys,json,math,random,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import imageio_ffmpeg
from functools import lru_cache

src,out=map(Path,sys.argv[1:3])
data=json.loads(src.read_bytes())
frames=data['frames']
W,H=1280,800
mint='#71f4cd'
gold='#ffbc6c'
white='#ecf8f6'
@lru_cache(None)
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',size)

bg=Image.new('RGB',(W,H),'#031225')
d=ImageDraw.Draw(bg)
for i in reversed(range(0,1000,4)):
    glow=math.exp(-(i/470)**2)
    d.ellipse((465-i,360-i,465+i,360+i),fill=(3+int(5*glow),18+int(39*glow),37+int(35*glow)))
rng=random.Random(336)
stars=[(rng.randrange(1000),rng.randrange(H),rng.choice((1,1,1,2))) for _ in range(220)]
def render(j):
    f=frames[j]
    im=bg.copy()
    d=ImageDraw.Draw(im)
    def dot(p,r,color):
        x,y=p
        d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    def text(x,y,s,n,color=white,b=False):
        d.text((x,y),s,font=font(n,b),anchor='lm',fill=color)
    cx,cz=f['center']
    def xy(p):
        return 458+174*(p[0]-cx),409-174*(p[1]-cz)
    for x,y,r in stars:
        dot(((x-174*cx)%1000,(y+174*cz)%H),r,'#226076' if r==1 else '#307083')
    for k in range(-4,5):
        for m in range(-4,5):
            x,y=xy((int(cx)+k,int(cz)+m))
            d.line((x-4,y,x+4,y),fill='#347281')
            d.line((x,y-4,x,y+4),fill='#347281')
    for dt,col in [(12,'#124452'),(6,'#17576a'),(3,'#26768a')]:
        if j>=dt:
            for a in frames[j-dt]['arms']:
                d.line([xy(p) for p in a],fill=col,width=3)
    for i,arm in enumerate(f['arms']):
        lit=f['mask'][i%4]
        points=[xy(p) for p in arm]
        for k,(a,b) in enumerate(zip(points,points[1:])):
            r=14-1.23*k
            for extra,c in [(2,'#062231'),(0,'#1b928b' if lit else '#266e8b')]:
                d.line((a,b),fill=c,width=int(2*(r+extra)))
                dot(a,r+extra,c)
                dot(b,r+extra,c)
            d.line((a,b),fill=mint if lit else '#76c0d0',width=3)
            dot(a,3.8 if k<6 else 2.4,white if lit else '#9ad9df')
        dot(points[-1],5,gold if lit else '#9ad9df')
    c=xy(f['center'])
    dot(c,43,'#071e31')
    dot(c,39,'#48b6aa')
    dot(c,34,'#103b51')
    for a in (-.68,.68):
        angle=f['angle']+a
        x,y=c[0]+23*math.cos(angle),c[1]-23*math.sin(angle)
        dot((x,y),10,white)
        dot((x+4*math.cos(f['angle']),y-4*math.sin(f['angle'])),5,'#052133')
    d.rectangle((921,0,W,H),fill='#06172a')
    d.line((921,0,921,H),fill='#245064',width=2)
    text(32,40,'KRAKEN    /    FREE SWIM',23,mint,True)
    text(32,766,'MuJoCo    /    arms only    /    1 unit between crosses',18)
    text(952,57,'Listening in motion',30,white,True)
    text(953,102,'Four apertures · eight arms',20)
    text(953,169,'RELATIVE PHASE',16,mint,True)
    for z,col in [(1,'#477d9a'),(2,mint)]:
        d.line([(954+i,236+25*math.sin(i/290*math.tau*z+z*f['p'])) for i in range(290)],fill=col,width=3)
    text(953,308,'Carrier difference and its double',17)
    text(953,378,'OPEN APERTURES',16,mint,True)
    for k,v in enumerate(f['mask']):
        x=954+74*k
        d.rounded_rectangle((x,414,x+59,462),radius=10,fill=gold if v else '#18374e')
        text(x+21,436,str(k+1),22,'#06172a' if v else white,True)
    for i,q in enumerate(frames[max(0,j-100):j+1][::-1]):
        for k,v in enumerate(q['mask']):
            if v:d.rectangle((1244-i*2.85,500+21*k,1247-i*2.85,515+21*k),fill=mint)
    text(953,620,'Recent openings',18)
    text(953,705,'%.2f s'%(f['t']/50),36,white,True)
    d.rectangle((953,755,1245,759),fill='#1d4559')
    d.rectangle((953,755,954+291*j/len(frames),759),fill=mint)
    return im

p=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x800','-r','25','-i','-','-an','-vcodec','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for j in range(len(frames)):
    im=render(j)
    if j==len(frames)//2:im.save(out.with_suffix('.png'))
    p.stdin.write(im.tobytes())
p.stdin.close()
assert p.wait()==0
