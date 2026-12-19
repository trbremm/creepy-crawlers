"""Silent portrait of recorded MuJoCo bodies and measured pressure sites."""
from pathlib import Path
from functools import lru_cache
import sys, gzip, json, random, math, subprocess
import numpy as np
import nerve_hud
from PIL import Image,ImageFont,ImageDraw
import imageio_ffmpeg

root=Path(sys.argv[1])
def read(k):return json.loads(gzip.decompress((root/('rich-'+k+'.gz')).read_bytes()))
life=[f for t in range(0,1250,125) for f in read('film'+str(t))]
joined=read('join-both')
control,contrast=[read(mode+'1250') for mode in ('unmodified','contrastOnly')]
for seq in (life,joined,control,contrast):
    dye=None
    for f in seq:
        if f.get('dye') is not None:dye=f['dye']
        f['dye']=dye
W,H=720,1280
mint='#79f4d0';gold='#ffc368';white='#f6faf3';blue='#9ebfd2';pink='#fb95ba';navy='#081929'
rng=random.Random(12)
dots=[(rng.random(),rng.random(),rng.uniform(.5,1.9)) for _ in range(175)]
@lru_cache(None)
def font(n,bold):
    return ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',n)
def text(d,x,y,s,n,c=white,b=True,anchor='lm'):
    d.text((x,y),s,font=font(n,b),anchor=anchor,fill=c)
def dot(d,p,r,c):
    x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
@lru_cache(None)
def water(w,h):
    y,x=np.mgrid[:h,:w]
    z=np.exp(-((x/w-.45)**2+(y/h-.32)**2)*3)
    z*=1+.04*np.sin(x*.035+y*.013+np.cos(y*.016))
    return Image.fromarray(np.stack([5+6*z,17+41*z,33+42*z],axis=2).astype('uint8'))
def scene(f,w,h):
    z=min(w,h)/4.09
    cx,cy=f['center']
    def xy(p):return w/2+(p[0]-cx)*z,h/2-(p[1]-cy)*z
    im=water(w,h).copy()
    mask=Image.fromarray(np.array(f['dye'],dtype=np.uint8).reshape((64,64))[::-1])
    mask=mask.transform((w,h),Image.Transform.AFFINE,(5/z,0,32.5+5*cx-w*2.5/z,0,5/z,31.5-5*cy-h*2.5/z),Image.Resampling.BILINEAR)
    im.paste('#b34586',(0,0,w,h),mask.point(lambda x:int(.8*x)))
    d=ImageDraw.Draw(im)
    for x,y,r in dots:
        dot(d,((x*w-z*cx)%w,(y*h+z*cy-f['t']*.045*r)%h),r,'#38647b' if r>1 else '#265568')
    points=list(map(xy,f['food']))
    if f['linked']:d.line(points[4:6],fill='#73c5a7',width=3)
    for i,p in enumerate(points):
        if 2<=i<=5:
            a=(i-3.5)*.57+(.17 if i%2 else -.17)
            r=1.14+.15*(i%3)
            base=xy((r*math.cos(a),r*math.sin(a)))
            d.line([p,base],fill='#5cb8a4',width=4 if f['stiff'] else 2)
            dot(d,base,z*.025,'#438a85')
        c=[gold,gold,mint,mint,mint,mint,'#a4a7c7','#a4a7c7'][i]
        dot(d,p,z*.073,'#26324b');dot(d,p,z*.055,c);dot(d,(p[0]-2,p[1]-2),z*.021,white)
    for i in reversed(range(8)):
        pts=list(map(xy,f['arms'][i]))
        for k in reversed(range(8)):
            a,b=pts[k:k+2]
            r=z*(.081-.0069*k)
            bulb=f['bulb'][i]
            colors=['#041e2e','#0f6b79','#32b9b1','#86efd9']
            for j,(scale,c) in enumerate(zip((1.14,1,.75,.32),colors)):
                off=-r*.12*j
                ends=[(u+off,v+off) for u,v in (a,b)]
                d.line(ends,fill=c,width=max(1,int(2*r*scale)))
                for p in ends:dot(d,p,r*scale,c)
            for s in [.25,.72]:
                p=(a[0]*(1-s)+b[0]*s,a[1]*(1-s)+b[1]*s)
                dot(d,p,r*.31,'#124463')
                dot(d,p,r*.19,white)
            if f['touch'][i][k]:dot(d,((a[0]+b[0])/2,(a[1]+b[1])/2),z*.024,gold)
    if w>=700:
        for i,arm in enumerate(f['arms']):
            u,v=xy(arm[-1])
            if math.hypot(u-w/2,v-h/2)>z*.99:
                dot(d,(u,v),12,'#10354d')
                text(d,u,v,str(i+1),16,white,True,'mm')
    a=f['yaw']
    def body(u,v):
        return w/2+z*(u*math.cos(a)-v*math.sin(a)),h/2-z*(u*math.sin(a)+v*math.cos(a))
    for j,c in enumerate(['#082a42','#217c91','#35acae','#56d0c3','#74e1cc']):
        r=1-j*.085
        d.polygon([body(-.29-j*.012+.54*r*math.cos(i*.063),.32*r*math.sin(i*.063)+j*.012) for i in range(100)],fill=c)
    for i,v in enumerate(f['bulb']):
        p=body(-.34+.15*math.cos(i*.785),.15*math.sin(i*.785))
        dot(d,p,z*.042,'#20526c');dot(d,p,z*(.009+.03*abs(v)),pink)
    for v in [-.17,.17]:
        p=body(-.025,v)
        dot(d,p,.083*z,'#07304c');dot(d,p,.064*z,gold)
        d.line([body(-.07,v),body(.018,v)],fill='#06172a',width=int(.041*z))
        dot(d,body(-.048,v+.025),.015*z,white)
    return im

def portrait(f,title,lines,part):
    im=Image.new('RGB',(W,H),navy)
    im.paste(scene(f,720,570),(0,128))
    d=ImageDraw.Draw(im)
    text(d,30,35,'KRAKEN    /    CHILDHOOD',20,mint)
    text(d,684,35,part,20,blue,True,'rm')
    text(d,28,87,title,40)
    text(d,30,161,'●  Scent in the water',21,pink)
    text(d,690,161,'%.2f s'%((f['t']-1)*.02),21,white,True,'rm')
    nerve_hud.draw(d,f,16,700,688)
    for j,line in enumerate(lines):text(d,30,1179+j*41,line,27,white if j==0 else blue,j==0)
    return im
chapters=[
 ('First sensations',['Eight arms start with the same wiring.','Each one learns from its own movement.']),
 ('Following a plume',['Food releases scent into the current.','The arms and head sample it separately.']),
 ('A shared disturbance',['Two green tips are joined by a spring.','Moving one can pull on the other.']),
 ('When the light fades',['Visual input dims. Scent and touch remain.','The brain keeps updating in the dark.']),
 ('A change of resistance',['Soft stems stiffen. Heavy objects loosen.','The same nervous system keeps learning.']),
 ('A second tide',['The garden cycles back to the start.','His brain and body keep their history.']),
 ('Cells come and go',['Persistent error can grow a memory cell.','Low error can prune it again.']),
 ('Different histories',['Each tree belongs to one arm.','The gold dots no longer match.']),
 ('Another dusk',['The arms stay curled close to the head.','Is the steady scent holding them there?']),
 ('One life, no resets',['The garden changes a second time.','We save this moment and split the future.'])]
def split(i):
    im=Image.new('RGB',(W,H),navy)
    d=ImageDraw.Draw(im)
    text(d,30,36,'CAJAL    /    TWO FUTURES',21,mint)
    text(d,30,89,'The same starting body',39)
    for j,(rows,name) in enumerate([(control,'Full scent'),(contrast,'Differences only')]):
        y=132+j*465
        im.paste(scene(rows[i],380,448),(0,y))
        text(d,20,y+28,name,23)
        text(d,20,y+417,'+ %.2f s'%(i*.02),21,blue,True)
        nerve_hud.draw(d,rows[i],376,y+25,334,True,j==1)
    text(d,30,1100,'Only the lower head loses the average',28)
    text(d,30,1143,'scent signal. Its arms can still smell.',27,blue,False)
    text(d,30,1202,'Live forks   /   half speed',20,mint)
    return im
def movie():
    for t in range(0,1250,2):
        title,lines=chapters[t//125]
        yield portrait(life[t],title,lines,'LIVE    /    %02d'%(t//125+1))
    for i in range(200):yield split(i)
    for i,f in enumerate(joined):
        lines=['Eight arms practiced one at a time.','The head learned from a recorded swim.'] if i<62 else ['Only learned tissue moved into this body.','Fast signals started from rest.']
        yield portrait(f,'A separate childhood',lines,'REUNION   /   ½×')
    for _ in range(80):
        yield portrait(joined[-1],'Two traces of experience',['Motor signals changed after 20 ms from','arm training and 100 ms from head training.'],'REUNION   /   PAUSED')
if __name__=='__main__':
    portrait(life[72],*chapters[0],'LIVE    /    01').save(root/'first.png')
    split(175).save(root/'fork.png')
    if '--check' not in sys.argv:
        with subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'childhood.mp4')],stdin=subprocess.PIPE) as proc:
            for im in movie():proc.stdin.write(im.tobytes())
            proc.stdin.close()
            assert proc.wait()==0
