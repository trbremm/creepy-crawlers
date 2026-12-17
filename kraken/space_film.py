"""Run from repo root with Python, Pillow, imageio-ffmpeg, Windows fonts and Node 22."""
import json, math, sys, tempfile, subprocess, random
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

root=Path("kraken/results")
cache=Path(tempfile.gettempdir())/"kraken-film.json"
if 'reuse' not in sys.argv:
    subprocess.run(['node','kraken/volume-film.mjs',str(cache)],check=True)
data=json.loads(cache.read_text())
F=data['frames']
evt=data['event']
assert [evt[k] for k in ('t','i','j')]==[132,1,2]
assert [(e['from'],e['delay']) for e in data['edges'][1:3]]==[(4,2),(9,2)]
assert all(len(f['v'])==8 and all(len(l)==32 for l in f['v']) for f in F)
gain=json.loads(Path('docs/kraken/birth.json').read_text())['nodes'][25]['gain']
for t in range(2,len(F)):
    for i in [1,2]:
        assert abs(F[t]['incoming'][i]-F[t-2]['v'][5][data['edges'][i]['from']]*data['edges'][i]['weight']*gain)<1e-12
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
for y in [414,936]:
    d.line((34,y,686,y),fill='#284154',width=2)
rng=random.Random(67)
dust=[(rng.randrange(720),rng.randrange(90,398),rng.randrange(1,3)) for _ in range(96)]
def color(x,alpha=1):
    base=(12,32,49)
    end=(83,255,225) if x>0 else (255,139,92)
    return tuple(int(a+(b-a)*alpha) for a,b in zip(base,end))
def frame(t,hold=False,frac=0):
    f=F[t]; im=bg.copy(); d=ImageDraw.Draw(im)
    def txt(x,y,s,n=23,c=white,b=False,anchor='lm'):
        d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)
    def ball(x,y,r,c):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    txt(34,42,'KRAKEN',34,white,True)
    txt(196,45,'/   FREE SWIM',21,mint,True)
    txt(685,43,('%05.2f s'%((t+1)/50)),28,white,True,'rm')
    txt(685,80,'PAUSED' if hold else '0.1x SPEED' if 116<=t<=148 else '0.5x SPEED',18,soft,True,'rm')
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
            col=mint if i==5 else ['#478da7','#67b4ba','#85c8c0'][i%3]
            d.line([p,q],fill='#0a263b',width=int(2*r+4))
            d.line([p,q],fill=col,width=int(2*r))
            ball(*p,r,col)
            ball(*p,1.9,'#def9ef')
        ball(*pts[-1],3,mint if i==5 else white)
        if i==5: tip=pts[-1]
    for k,col in [(1,'#306079'),(.91,'#5196a7'),(.76,'#70c8c3')]:
        d.polygon([local(-24+45*k*math.cos(j*.1),26*k*math.sin(j*.1)) for j in range(64)],fill=col)
    for z in [-15,15]:
        ball(*local(-1,z),8,'#d7f0db');ball(*local(1,z),5,'#072338')
    d.line([tip,(tip[0]+22,tip[1]-22)],fill=mint,width=2)
    txt(tip[0]+25,tip[1]-24,'6',21,mint,True)
    txt(34,385,'JET',18,soft,True)
    d.line([(86+2*j,391-34*F[max(0,t-105+j)]['jet']) for j in range(106)],fill=mint,width=3)
    txt(685,385,'Arm 6 highlighted',20,mint,False,'rm')
    txt(34,452,'The brain in time',32,white,True)
    txt(686,455,'8 lobes  /  256 cells',22,soft,False,'rm')
    def pos(i,j,age):
        return (61+j*17+age*4.2,711+i*21-age*8-j*1.2)
    for age in range(24,-1,-1):
        if age>t:continue
        if age%8==0:
            corners=[pos(i,j,age) for i,j in [(0,0),(0,31),(7,31),(7,0),(0,0)]]
            d.line(corners,fill='#285063',width=1)
        for i,row in enumerate(F[t-age]['v']):
            for j,v in enumerate(row):
                a=abs(v)
                if age:
                    if a<.16:continue
                    p=pos(i,j,age)
                    d.line([p,pos(i,j,age-1)],fill=color(v,(.12+.55*a)*(1-age/32)),width=1+int(2*a))
                else:
                    x,y=pos(i,j,0)
                    ball(x,y,6.6,'#081622')
                    ball(x,y,2+3.4*a,color(v,.18+.82*a))
    txt(34,526,'Past',20,soft,True)
    txt(34,554,'480 ms',18,soft)
    txt(37,683,'NOW',17,mint,True)
    for i in range(8):
        txt(37,711+i*21,str(i+1),16,mint if i==5 else soft,True,'mm')
    for j in (4,9,25):
        x,y=pos(5,j,0)
        d.ellipse((x-8,y-8,x+8,y+8),outline=white,width=2)
        d.line((x,y+9,x,872),fill='#79939b')
        txt(x,886,str(j),17,white,True,'mm')
    for x,c,s in [(37,mint,'Positive'),(194,coral,'Negative')]:
        ball(x+5,910,5,c);txt(x+20,909,s,20,soft)
    txt(686,909,'Lines trail into the past',19,soft,False,'rm')
    txt(34,972,'Lobe 6',29,white,True)
    txt(685,973,'Two inputs  /  40 ms travel',21,soft,False,'rm')
    for j,k,y in [(4,1,1034),(9,2,1122)]:
        v=f['v'][5][j]
        def path(u):
            return 118+425*u, y+(1078-y)*u*u
        d.line([path(i/40) for i in range(41)],fill='#294657',width=6)
        for age in (2,1,0):
            if t<age:continue
            w=F[t-age]['v'][5][j]*gain*data['edges'][k]['weight']
            if age==2:assert abs(w-f['incoming'][k])<1e-12
            a=(age+frac)/2
            start=max(0,a-.49)
            end=min(1,a)
            if start<end:
                d.line([path(start+(end-start)*i/16) for i in range(17)],fill=color(w,.25+.73*abs(w)),width=5)
            if a<=1:
                x1,y1=path(a)
                ball(x1,y1,6+abs(w)*4,color(w,.4+.58*abs(w)))
                ball(x1,y1,2.4,white)
        ball(81,y,31,color(v,.35+.65*abs(v)))
        txt(81,y,str(j),25,'#061322',True,'mm')
    v=f['v'][5][25]
    ball(578,1078,41,color(v,.35+.65*abs(v)))
    txt(578,1078,'25',29,'#061322',True,'mm')
    txt(684,1140,('%+.2f'%v),23,white,True,'rm')
    z=f['z'];a,b=f['incoming'][1:3];o=math.tanh(z-a-b)
    linear=math.tanh(z-a)+math.tanh(z-b)-2*o
    actual=v-o
    if hold:
        caption='Cell 25 softens the combined push.'
        line='Separate changes sum to %.2f   /   together %.2f'%(linear,actual)
    elif t<116:
        caption='Watch cells 4 and 9 feed cell 25.'
        line='Both connections reverse the signal sign.'
    elif t<=148:
        caption='Two signals meet in cell 25.'
        line='Orange inputs push its activity downward.'
    elif t<320:
        caption='The bright front layer is now.'
        line='Each row follows one arm. Older activity recedes.'
    elif t<480:
        caption='Watch the jet pulse above.'
        line='Cell 25 helps drive the jet in every lobe.'
    else:
        caption='The swimmer controls every stroke.'
        line='No steering or added touch signals.'
    txt(36,1191,caption,28,white,True)
    txt(36,1237,line,23,soft)
    return im

if 'test' in sys.argv:
    for t in (132,448):
        frame(t,t==132).save(cache.with_name('vol%d.png'%t))
else:
    out=root/'space-time.mp4'
    proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    for t in range(650):
        repeats=5 if 116<=t<=148 else 1
        for subtick in range(repeats):
            proc.stdin.write(frame(t,frac=subtick/repeats).tobytes())
        if t==132:
            still=frame(t,True,0.8)
            still.save(root/'space-time.png')
            proc.stdin.write(still.tobytes()*85)
    proc.stdin.close()
    assert proc.wait()==0
    print(out,out.stat().st_size)
