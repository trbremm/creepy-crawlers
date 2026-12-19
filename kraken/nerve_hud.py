"""Measured strip charts on eight anatomical addresses. No clock-driven decoration."""
from math import tanh
from functools import lru_cache
from PIL import ImageFont
WHITE='#effbff'
SOFT='#9cbfd1'
CYAN='#61e4f6'
GOLD='#ffcb6e'
ROSE='#ff91c4'
MINT='#82f6c6'
LINE='#214562'
DIM='#17304a'
@lru_cache(None)
def face(size):
    return ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',size)
def mix(a,b,x):
    x=min(1,max(0,x))
    return tuple(round(int(a[i:i+2],16)*(1-x)+int(b[i:i+2],16)*x) for i in [1,3,5])

def draw(d,f,x,y,width,compact=False,contrast=False):
    height=391 if compact else 433
    end=x+width
    a=x+(91 if compact else 128)
    step=(end-a-10)/8
    xs=[a+(i+.5)*step for i in range(8)]
    def dot(u,v,r,c):
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    def label(u,v,s,c=WHITE,align='lm',n=None):
        d.text((u,v),s,font=face(n or (17 if compact else 21)),fill=c,anchor=align)
    d.rounded_rectangle((x,y,end,y+height),radius=15,fill='#081d33',outline='#315775',width=2)
    for u in xs:
        d.line((u,y+33,u,y+height-13),fill='#12334c')
    for v in range(y+39,y+height-10,15):
        d.line((a,v,end-12,v),fill='#0e2940')
    label(x+13,y+20,'IN' if compact else 'ARM  /  IN',CYAN)
    def arrow(u,v,c):
        d.line((u,v-7,u,v+3),fill=c,width=2)
        d.polygon([(u-5,v+2),(u+5,v+2),(u,v+8)],fill=c)
    arrow(x+(47 if compact else 118),y+20,CYAN)
    for j,u in enumerate(xs):label(u,y+20,str(j+1),WHITE,'mm')
    def meter(name,dy,values,color,signed=False):
        v=y+dy
        label(x+13,v,name,color)
        for u,val in zip(xs,values):
            size=step*.39
            d.line((u-size,v,u+size,v),fill=LINE,width=6)
            origin=u if signed else u-size
            if signed:d.line((u,v-6,u,v+6),fill=SOFT,width=1)
            if abs(val)>.003:
                tip=origin+min(1,max(-1,val))*size*(1 if signed else 2)
                d.line((origin,v,tip,v),fill=color,width=7)
    meter('Sight',51,[tanh(2*x) for x in f['eye']],CYAN)
    meter('Scent',80,[max([n]+c) for n,c in zip(f['nose'],f['chemical'])],ROSE)
    meter('Touch',109,[sum(r)/8 for r in f['touch']],GOLD)
    meter('Bend in' if compact else 'Joint angle',138,[max(map(abs,r))/1.2 for r in f['angles']],MINT)
    # Descending sector signal after the olfactory fork and before the arm plane.
    mean=sum(f['bulb'])/8 if contrast else 0
    signal=[tanh(3*(f['field'][9*i+8]+.8*(b-mean))) for i,b in enumerate(f['bulb'])]
    d.line((x+10,y+155,end-10,y+155),fill=LINE)
    label(x+13,y+177,'Head',WHITE)
    label(x+13,y+208,'Ring',WHITE)
    label(x+13,y+252,'Arms',WHITE)
    d.rounded_rectangle((xs[0]-12,y+198,xs[-1]+12,y+218),radius=10,outline='#457598',width=2)
    for i,u in enumerate(xs):
        d.line((u,y+178,u,y+235),fill='#507b97',width=2)
        dot(u,y+177,9,'#254a6a')
        dot(u,y+177,2+6*abs(signal[i]),ROSE if signal[i]<0 else CYAN)
        r=tanh(abs(f['ring'][i])*6)
        dot(u,y+208,7,'#102941')
        dot(u,y+208,2+5*r,mix('#457189',MINT,.2+.8*r))
        points=[]
        for j,(p,q,e,bud) in enumerate(f['nest'][i]):
            level=(j+1).bit_length()-1
            w=u+((j+1.5)/2**level-1.5)*step*.96
            z=y+238+level*(13 if compact else 18)
            if j:
                d.line([points[(j-1)//2],(w,z)],fill=mix('#2e516e',CYAN,abs(q)),width=1 if compact else 2)
            points.append((w,z))
        for (w,z),(p,q,e,bud) in zip(points,f['nest'][i]):
            dot(w,z,(1.6 if compact else 2.4)+abs(p),mix('#487996',MINT,abs(p)*1.5))
            if bud is not None:dot(w,z-5,1.3 if compact else 2.1,GOLD)
    at=292 if compact else 310
    d.line((x+10,y+at,end-10,y+at),fill=LINE)
    label(x+13,y+at+19,'OUT',MINT)
    arrow(x+(65 if compact else 73),y+at+19,MINT)
    label(end-13,y+at+19,'Motor drive' if compact else 'Gold dots = added cells',SOFT,'rm',16 if compact else 18)
    meter('Bend',at+47,[sum(v)/8/.24 for v in f['torque']],MINT,True)
    meter('Grip',at+76,[sum(v)/8 for v in f['suck']],GOLD)
    if not compact:
        n=sum(v[3] is not None for arm in f['nest'] for v in arm)
        label(x+13,y+411,'Bend direction is signed. Grip shows suction drive.',SOFT,'lm',17)
        label(end-13,y+411,f'+{n} cells',GOLD,'rm',18)
