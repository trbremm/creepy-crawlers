"""Silent portrait films of v14 and v15, swimmers A and B. Run from repository root."""
from pathlib import Path
import math
import json
import subprocess
import sys
from functools import lru_cache
import imageio_ffmpeg as ff
from PIL import Image, ImageDraw, ImageFont

root=Path(sys.argv[1])
W,H=720,1120
ice='#edf8ff'
fog='#a2c2d5'
mint='#65efd2'
amber='#ffb174'
navy='#061826'
@lru_cache(None)
def font(n,bold):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',n)


def label(x,y,s,n=26,c=ice,b=False,anchor='lm'):
    d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)


def dot(p,r,c,border=None):
    x,y=p
    d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=border,width=2)



def read(name):
    return json.loads((root/name).read_bytes())


wave='--wave' in sys.argv
contact='--contact' in sys.argv
if contact:
    films=[read('contact-'+m+'.frames') for m in ['sham','exchange']]
    rows=[r for r in read('contact1.json') if not r['approach'] and r['after']]
    assert films[0][:117]==films[1][:117]
    assert [r['hold'] for r in rows]==[2,108]
elif wave:
    films=[read(m+'.frames') for m in ['sham','exchange']]
    rows=read('body0.json')[0:4:2]
    panel=read('wave.json')[0]
    assert panel['pair']==[12,15] and [r['first'] for r in rows]==[1,-1]
else:
    w=next(x for x in read('worlds.json') if x['depth']==6)
    twin=read('bridge.json')[0]
    original=read('6-11.json')
    films=[read(m+'.frames') for m in ['live','twin']]
    rows=read('settled0.json')[6:8]
    assert rows[0]['pair']==rows[1]['pair']==[14,57]
if not contact:assert films[0][:124]==films[1][:124]
for movie,row in zip(films,rows):
    if contact:
        assert row['at']==2 and row['first']==-1
        assert row['tape']==''.join(str(int(f['hits'][0])+2*int(f['hits'][1])) for f in movie[114:])
        continue
    start=124+row['at']
    assert all(f['hits'][(row['first']+1)//2] for f in movie[start:start+25])
    assert not any(any(f['hits']) for f in movie[124:start])


def begin(title,subtitle):
    global im,d
    im=Image.new('RGB',(W,H),navy)
    d=ImageDraw.Draw(im)
    label(35,42,'KRAKEN    /    PRESSURE BRAIN     +     '+('15' if wave or contact else '14'),22,mint,True)
    label(35,107,title,42,ice,True)
    label(35,171,subtitle,26,fog)


def matrix(compare):
    begin('One changed lesson' if compare else '127 lessons, 4,096 pairs',
          'Flip the feedback on pair 11 × 63.' if compare else 'Each square pairs two input ports.')
    group=set(twin['group'])
    axis=[sorted(range(64),key=lambda j:j+b*64 in group) for b in range(2)]
    def cell(pair,color):
        x=72+9*axis[0].index(pair[0])
        y=248+9*axis[1].index(pair[1])
        d.rectangle((x,y,x+7,y+7),color)
        return x+4,y+4
    for pair,a,b in zip(w['test'],original['fresh']['answers'],twin['answers']):
        cell(pair,mint if compare and a!=b else '#26445a')
    for pair in w['pairs']:
        cell(pair,amber)
    x,y=cell(twin['edge'],ice)
    d.ellipse((x-13,y-13,x+13,y+13),outline=ice,width=3)
    label(360,886,'2,049 predictions flip' if compare else '127 taught pairs in orange',35,mint if compare else amber,True,'mm')
    label(360,947,'1,920 unseen answers stay the same.' if compare else 'All 3,969 unseen predictions were correct.',27,ice,False,'mm')
    label(360,1030,'Rows and columns grouped by the split',24,fog,False,'mm')
    label(360,1065,'in the training graph. World 11 only.',24,fog,False,'mm')


def pulse(compare):
    begin('One pulse, two futures', 'Lesson 43    /    Right memory 15    /    World 105')
    label(35,270,'Returning pulse magnitude',31,ice,True)
    for k,sample in enumerate(panel['samples']):
        y=365+k*125
        strength=abs(sample['incoming'])
        color=[mint,amber][k]
        label(35,y-30,['Original','Substituted'][k],26,color,True)
        d.rectangle((35,y,35+470*strength,y+25),color)
        label(675,y+9,f'{strength:.4f}',29,color,True,'rm')
    label(35,590,'The cue and reward stay the same.',28)
    label(35,642,'Only the returning pulse changes for one tick.',27)
    if compare:
        label(35,765,'24 lessons later',36,mint,True)
        label(35,835,'The two brains disagree on pair 12 × 15.',28)
        label(35,891,'We test that cue on the same simulated body.',27)
        label(35,1040,'Only one of three postures reversed its reach.',26,fog)
    else:
        label(35,765,'Stored pressure before the pulse',30,ice,True)
        label(35,830,'Both start at −0.944.',28)
        label(35,920,'After the pulse',30,ice,True)
        label(35,980,'Original  −0.952       Substituted  −1.875',28)


def swim(t):
    if contact:
        begin('Same approach. Same touch.', 'Swimmer B    /    Pressure reaches the eyes after touch')
    else:begin('Same cue. Opposite reach.', ('Pair 12 × 15' if wave else 'Unseen pair 14 × 57')+'    /    Swimmer A    /    ¼ speed')
    for k,movie in enumerate(films):
        f=movie[t]
        base=419+418*k
        cx,cz=f['center']
        def xy(p):
            return 326+100*(p[0]-cx),base-100*(p[1]-cz)
        d.rounded_rectangle((24,212+k*418,696,618+k*418),25,'#0c293c')
        for i in range(-4,6):
            for j in range(-3,4):
                x,y=xy((int(cx)+i*.75,int(cz)+j*.75))
                if 40<x<678 and base-180<y<base+176:dot((x,y),1.6,'#30546b')
        if contact:
            label(49,base-164,['Positive','Negative'][k],26,ice,True)
        else:label(49,base-164,['Original','Pulse swap' if wave else 'Flipped'][k],26,ice,True)
        for arm in f['arms']:
            pts=list(map(xy,arm))
            for j,(p,q) in enumerate(zip(pts,pts[1:])):
                r=7-.57*j
                d.line((p,q),fill='#54bdbe',width=int(2*r))
                dot(p,r,'#54bdbe')
                dot(p,1.7,ice)
            dot(pts[-1],4,mint)
        a=f['angle']
        def local(x,y):
            return 326+x*math.cos(a)-y*math.sin(a),base-x*math.sin(a)-y*math.cos(a)
        for scale,c in [(1,'#257b90'),(.87,'#96edda')]:
            d.polygon([local(-25+43*scale*math.cos(j*.0982),27*scale*math.sin(j*.0982)) for j in range(64)],fill=c)
        for z in (-13,13):
            dot(local(1,z),8,ice)
            dot(local(4,z),5,navy)
        for j,p in enumerate(f['food']):
            if f['hits'][j]:dot(xy(p),20,navy,mint)
            dot(xy(p),10,amber,ice)
        if any(f['hits']):label(662,base-164,'Contact',25,mint,True,'rm')
    if contact:
        caption='Pressure disconnected through first contact' if t<=116 else f'{(t-116)*20} ms after first contact     /     ¼ speed'
        label(360,1075,caption,25,fog,False,'mm')
    else:label(360,1075,'B touched too early. C chose the same side twice.' if wave else 'Same body and food. Only training differed.',25,fog,False,'mm')


path=root/('contact.mp4' if contact else 'pulse.mp4' if wave else 'bridge.mp4')
proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
    '-s',f'{W}x{H}','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast',
    '-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
if contact:
    for t in range(97,224):
        swim(t)
        if t==163:im.save(root/'contact.png')
        for _ in range(62 if t==116 else 2):proc.stdin.write(im.tobytes())
    begin('How long did contact last?', 'First uninterrupted contact on the same side')
    for i,(tag,n) in enumerate([('Positive',2),('Disconnected',43),('Negative',108)]):
        y=305+i*202
        label(36,y,tag,32,ice,True)
        label(680,y,['40 ms','860 ms','≥ 2,160 ms'][i],30,mint,True,'rm')
        d.rounded_rectangle((36,y+55,684,y+97),6,'#223e51')
        d.rounded_rectangle((36,y+55,36+n*6,y+97),6,mint)
    label(36,930,'The negative run was still touching at the end.',26)
    label(36,992,'One simulated posture. The positive run briefly',24,fog)
    label(36,1030,'touched the same target again after releasing.',24,fog)
    for _ in range(105):proc.stdin.write(im.tobytes())
else:
    for compare in (False,True):
        if wave:pulse(compare)
        else:matrix(compare)
        if compare:im.save(root/'map.png')
        for _ in range(105):proc.stdin.write(im.tobytes())
    for t in range(108,186):
        swim(t)
        if t==151:im.save(root/'grip.png')
        for _ in range(2):proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0 and ff.count_frames_and_secs(str(path))[0]==(419 if contact else 366)
