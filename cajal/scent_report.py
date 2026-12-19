"""Summarize Cajal's omission runs. Run from repository root with Pillow."""
import json
import sys
from pathlib import Path
from statistics import mean
from PIL import Image, ImageDraw, ImageFont

out = Path('kraken/results/scent-v1')
out.mkdir(parents=True, exist_ok=True)
data = {}
for variant in ['native', 'bridge', 'later']:
    runs = data[variant] = []
    for i in range(3):
        case = json.loads((Path(sys.argv[1]) / f'{variant}{i}.json').read_text())
        lag = case['lag']
        result = {}
        runs.append(result)
        for name, group in case['groups'].items():
            h = [row['h'] for row in group['training']]
            drops = [t for t in range(len(h)-1) if h[t]-h[t+1] > .29]
            assert drops == group['meals']
            record = result[name] = dict(deliveries=drops)
            for test, rows in group['probes'].items():
                curve = [v['delta'] for v in rows]
                peak = max(range(len(curve)), key=curve.__getitem__)
                s = record[test] = dict(peak_tick=peak, due=curve[lag], peak=curve[peak],
                    max_abs=max(map(abs, curve)), motor=max(v['motor'] for v in rows),
                    cue_due=rows[lag]['cue']['relief'], air_due=rows[lag]['air']['relief'],
                    curve=[round(v, 10) for v in curve])
                if 'cut' in rows[0]:
                    s.update(cut=max(abs(v['cut']) for v in rows),
                             motor_cut=max(v['motorCut'] for v in rows),
                             first_motor=next((t for t,v in enumerate(rows) if v['motorCut']>1e-9), None))
                print(variant,i,name,test,{k:round(v,9) if v else v for k,v in s.items() if k not in ('curve','cue_due','air_due')})
(out/'summary.json').write_text(json.dumps(data,indent=1)+'\n', encoding='utf8')


im = Image.new('RGB',(800,1120),'#091c28')
draw = ImageDraw.Draw(im)
white,muted,grid = '#f2f7f5','#acc5ce','#294653'
def label(x,y,s,size=26,color=white,bold=False,anchor='lt'):
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size)
    draw.text((x,y),s,font=font,fill=color,anchor=anchor)
label(40,35,'CAJAL    /    EXPERIMENTAL KRAKEN',23,'#62e1c4',True)
label(38,85,'One sniff. No dinner.',58,white,True)
label(40,170,'Predicted hunger relief from scent minus blank air',28)
label(40,212,'Each row averages three starts. A full meal is 100%.',25,muted)
def x(t): return 100+t*12
for i,(variant,name,title,peaks,col) in enumerate([
    ('bridge','empty','Smell alone',[],'#b1c8da'),
    ('bridge','paired','Three meals at 240 ms',[12],'#62e1c4'),
    ('later','paired','Three meals at 480 ms',[24],'#8dbaff'),
    ('bridge','jitter','Meals at 860, 80 and 680 ms',[4,34,43],'#ffbb65')]):
    curve=[mean(vals)/.3*100 for vals in zip(*(run[name]['live']['curve'] for run in data[variant]))]
    base=425+i*185
    label(38,base-159,title,29,col,True)
    for pct in (0,20,40):
        y=base-pct*2.35
        draw.line((100,y,x(54),y),grid,2)
        label(84,y,str(pct)+'%',20,muted,anchor='rm')
    points=[(x(t),base-v*2.35) for t,v in enumerate(curve)]
    draw.line(points,col,5,joint='curve')
    for t in peaks:
        a,b=points[t]
        draw.ellipse((a-6,b-6,a+6,b+6),fill=col)
        label(a,b-13,str(t*20),22,col,True,'mb')
for t in range(0,51,10):
    label(x(t),1006,str(t*20),22,muted,anchor='mt')
label(410,1056,'Milliseconds since scent onset',25,white,True,'mt')
im.save(out/'scent.png')
