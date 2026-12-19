"""Silent portrait films of v13, swimmer B. Run from repository root."""
from pathlib import Path
import math
import json
import subprocess
import sys
from functools import lru_cache
import imageio_ffmpeg as ff
from PIL import Image, ImageDraw, ImageFont

root=Path(sys.argv[1])
movie=json.loads((root/'frames.json').read_bytes())
wave,cut=json.loads(Path('kraken/results/pressure-v2/wave.json').read_bytes())[2:4]
assert wave['id']==1 and wave['connected'] and not cut['connected']
W,H=720,1120
ice='#edf8ff'
fog='#a2c2d5'
mint='#65efd2'
amber='#ffb174'
navy='#061826'
sea=Image.new('RGB',(W,H),navy)
paint=ImageDraw.Draw(sea)
for y in range(160,840):
    a=1-abs(y-500)/340
    paint.line((0,y,W,y),(6,int(28+17*a),int(45+19*a)))


@lru_cache(None)
def font(n,bold):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',n)


def label(x,y,s,n=26,c=ice,b=False,anchor='lm'):
    d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)


def dot(p,r,c,border=None):
    x,y=p
    d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=border,width=2)


def color(x):
    target=(97,245,210) if x>=0 else (255,156,102)
    a=min(1,abs(x)**.42)
    return tuple(round(p+(q-p)*a) for p,q in zip((34,78,100),target))


def begin(title,tag,t):
    global im,d
    im=sea.copy()
    d=ImageDraw.Draw(im)
    label(34,40,'KRAKEN    /    V13     +     SWIMMER B',21,mint,True)
    label(34,103,title,43,ice,True)
    label(34,202,tag,26,ice,True)
    label(685,202,t,25,fog,False,'rm')


def swimmer(name,n):
    f=movie[name][n]
    feed=name=='feed'
    if feed:
        k,t=divmod(n*2,241)
        r=movie['timeline'][k]
        tag='Listening'
        if t>=124:
            tag='Reaching'
            if k<2 and t>=124+r['at']:tag='Grip without taste'
            if k==2 and t>=229:tag='Missed both'
            if k==3 and t>=124+r['at']:tag='Meal absorbed'
        begin('Four food offers',f'{k+1} / 4    {tag}',f'{n/25:.2f} s')
    else:
        begin('Swimming on his own','Arms only    /    No food',f'{n/25:.2f} s')
    cx,cz=f['center']
    def xy(p):
        return 360+136*(p[0]-cx),525-136*(p[1]-cz)
    for i in range(-4,5):
        for j in range(-4,5):
            x,y=xy((int(cx)+i*.75,int(cz)+j*.75))
            if 242<y<823:
                d.line((x-4,y,x+4,y),'#35617a',2)
                d.line((x,y-4,x,y+4),'#35617a',2)
    a=f['angle']
    def local(x,y):
        return 360+x*math.cos(a)-y*math.sin(a),525-x*math.sin(a)-y*math.cos(a)
    for i,arm in enumerate(f['arms']):
        pts=list(map(xy,arm))
        for j,(p,q) in enumerate(zip(pts,pts[1:])):
            r=10-j*.83
            for extra,c in [(2,'#0a3845'),(0,'#52b9be')]:
                d.line((p,q),fill=c,width=int(2*(r+extra)))
                dot(p,r+extra,c)
            dot(p,2.4,ice)
        dot(pts[-1],6,color(f['signal'][i]),ice)
    for scale,c in [(1,'#257b90'),(.89,'#5fccc4'),(.73,'#96edda')]:
        d.polygon([local(-34+59*scale*math.cos(j*.0982),37*scale*math.sin(j*.0982)) for j in range(64)],fill=c)
    for z in (-18,18):
        dot(local(1,z),11,ice)
        dot(local(4,z),6,navy)
    for p in f['food']:
        dot(xy(p),13,amber,ice)
    label(34,878,'Pressure feedback by lobe',29,ice,True)
    for i,v in enumerate(f['signal']):
        x=72+i*82
        d.rounded_rectangle((x-34,919,x+34,986),10,color(v))
        label(x,952,str(i),26,navy if abs(v)>.12 else ice,True,'mm')
    label(35,1023,'Positive',22,mint)
    label(146,1023,'Negative',22,amber)
    label(685,1023,f'Energy   {f["energy"]*100:.1f}%',23,ice,True,'rm')
    label(34,1081,'First two offers give no taste or calories.' if feed else 'The camera follows him. Watch the grid move.',24,fog)


def ripple(n):
    k=min(35,n//10)
    begin('One missing taste','Pressure replay    /    20x slower',f'{k*20} ms')
    label(360,278,'Across eight connected lobes',29,ice,True,'mm')
    def ring(cx,cy,r,record,large):
        values=record['delta'][k]
        pts=[]
        for i in range(8):
            a=math.pi*(i-wave['origin'])/4-math.pi/2
            pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
        d.line(pts+[pts[0]],'#497487',5)
        for i,p in enumerate(pts):
            v=values[i]
            dot(p,41 if large else 16,color(math.copysign(math.log10(1+10000*abs(v))/4,v)),
                ice if abs(v)>1e-10 else '#45637b')
            if large:label(*p,str(i),29,navy if abs(v)>.001 else ice,True,'mm')
    ring(360,566,196,wave,True)
    label(360,537,'Lobes affected',25,fog,False,'mm')
    label(360,591,str(sum(abs(v)>1e-10 for v in wave['delta'][k]))+' / 8',44,ice,True,'mm')
    ring(129,963,80,cut,False)
    label(257,897,'With links cut',31,ice,True)
    label(257,952,'Only the source responds.',25,fog)
    label(257,1000,'Positive',23,mint)
    label(380,1000,'Negative',23,amber)
    label(35,1084,'Difference after removing one signal. Log brightness.',23,fog)


for name,count in [('swim',300),('feed',482),('wave',360)]:
    path=root/(name+'.mp4')
    proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{W}x{H}','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast',
        '-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
    for n in range(count):
        if name=='wave':ripple(n)
        else:swimmer(name,n)
        if n==50 or (name=='feed' and n==431):im.save(root/(name+str(n)+'.png'))
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    assert ff.count_frames_and_secs(str(path))[0]==count
    print(name,count,path.stat().st_size)
