"""Summarize the live run and draw the held-out fixed replay. Requires Pillow."""
from pathlib import Path
import json
from statistics import mean
import sys
from PIL import Image,ImageDraw,ImageFont

out = Path('kraken/results/interference-v1')
replay = json.loads((out/'replay.json').read_text())['results']
tuner = json.loads((out/'tuner.json').read_text())
case = json.loads((Path(sys.argv[1])/'generalPhase0.json').read_text())
data = {}
for name,g in case['groups'].items():
    rows=g['training']
    assert [t for t in range(len(rows)-1) if rows[t]['h']-rows[t+1]['h']>.29] == g['meals']
    data[name]={}
    for test,trace in g['probes'].items():
        y=[v['delta'] for v in trace]
        data[name][test]=dict(peak_tick=y.index(max(y)),due=y[12],cut_due=trace[12].get('cut'),
                              curve=[round(x,9) for x in y])
        print(name,test,y.index(max(y)),y[12],trace[12].get('cut'))
(out/'live.json').write_text(json.dumps(data,indent=2)+'\n')
im=Image.new('RGB',(800,1120),'#0b1c2a')
d=ImageDraw.Draw(im)
white='#fbf6ec'
sub='#a5bdca'
def text(x,y,s,size=24,c=white,b=False,anchor='lt'):
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',size)
    d.text((x,y),s,fill=c,font=font,anchor=anchor)
text(38,40,'CAJAL    /    FIXED SIGNAL REPLAY',22,'#76e1cc',True)
text(36,94,'Can both signals get through?',48,white,True)
text(38,183,'Prediction error relative to silence. Lower is better.',26,sub)
text(38,229,'0 is perfect. 1 means as much error as silence.',26,sub)
for i,(title,rows) in enumerate([
    ('Two messages, one local circuit',[(name,[v['relativeRMSE'] for v in replay[key]]) for key,name in
    [('plain','Shared learning'),('damp','Damp repeats'),('phase','Phase join'),('pooled','Join, pool credit')]]),
    ('Can the other seven arms tune the eighth?',[(name,[v[key] for v in tuner]) for key,name in
    [('local','Local'),('sync','Head, in sync'),('spread','Head, staggered'),('constant','Fixed settings')]])]):
    top=305+i*375
    text(38,top,title,30,white,True)
    for k,(x,c,name) in enumerate([(330,'#76e1cc','Frequent'),(557,'#ffb96a','Occasional')]):
        text(x,top+62,name,22,c,True)
        for j,(label,series) in enumerate(rows):
            y=top+120+j*57
            if not k:text(38,y,label,25,white,False,'lm')
            v=mean(pair[k] for pair in series)
            d.rectangle((x,y-8,x+119,y+8),fill='#243a4b')
            d.rectangle((x,y-8,x+119*min(v,1),y+8),fill=c)
            text(x+132,y,f'{v:.3f}',21,c,True,'lm')
text(38,1052,'Three seeds per row. Separate tests with different training lengths.',21,sub)
im.save(out/'phase.png')


episodes=json.loads((out/'episodes.json').read_text())['changing']
im=Image.new('RGB',(800,1060),'#0b1c2a')
d=ImageDraw.Draw(im)
mint,gold='#76e1cc','#ffb96a'
text(38,42,'CAJAL    /    SIMULATED SIGNAL REPLAY',22,mint,True)
text(36,96,'Eight ticks to retune',53,white,True)
text(38,184,'Seven arms report power. One learns two signals.',27,sub)
text(38,230,'Only the timing of the adjustment changes below.',26,sub)
for i,(label,r,c) in enumerate([('Harmonic warning',episodes[0]['episodes'],mint),
                                  ('Same window shifted later',episodes[0]['rotations'][-1],gold)]):
    y=300+115*i
    text(38,y,label,26,c,True)
    text(755,y,f"Ticks {r['last']-7} to {r['last']}",24,c,False,'rt')
    d.rectangle((40,y+54,755,y+63),fill='#334955')
    x=40+715*(r['last']-7-512)/1536
    d.rectangle((x,y+44,x+715*8/1536,y+74),fill=c)
text(38,540,'Prediction error after learning',33,white,True)
text(38,601,'Lower is better. Silence scores 1. Mean of three seeds.',24,sub)
for x,name in [(440,'Frequent'),(612,'Occasional')]:
    text(x,667,name,24,sub,True)
for i,(mode,label) in enumerate([('fixed','Fixed settings'),('continuous','Continuous tuning'),
  ('episodes','Harmonic warning'),('rotations','Shifted by 811 ticks'),('holdSum','Shifted, one setting held')]):
    y=724+58*i
    c=mint if i in (2,4) else gold if i==3 else white
    text(38,y,label,25,c,True)
    for k in range(2):
        v=mean((r[mode][-1] if i==3 else r[mode])['errors'][k] for r in episodes)
        text(444+174*k,y,f'{v:.3f}',26,c,True)
text(38,1012,'The shift shown was the worst of eight tested.',23,sub)
im.save(out/'episodes.png')
