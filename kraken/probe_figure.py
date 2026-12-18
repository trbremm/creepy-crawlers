"""Chart from paired outcomes. Draw without a plotting dependency."""
from pathlib import Path
import json

root=Path(__file__).resolve().parents[1]
def read(arm):
    return json.loads((root/f'kraken/results/probe-{arm}/tests.json').read_bytes())

block=read('block')
mixed=read('timing')
ink='#36271d'
green='#15645e'
red='#98462a'
pale='#fff9ee'
lines=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img">',
       '<title>Learning when a movement matters</title>',
       '<desc>Paired simulations of the swimmer and anchored arm. A late motor copy usually reverses the correction. Matching timing separately recovers useful actions.</desc>']
def rect(x,y,w,h,fill):
    lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}"/>')
def text(x,y,value,size=18,color=ink,bold=400,anchor='start'):
    lines.append(f'<text font-family="Arial,sans-serif" x="{x}" y="{y}" fill="{color}" font-weight="{bold}" text-anchor="{anchor}" font-size="{size}">{value}</text>')
rect(0,0,1200,630,pale)
text(44,55,'When did my movement matter?',36,ink,700)
text(44,93,'Two target motors are blocked. The other six try to change the speed difference between those joints.',21)
text(44,158,'1    Test the action and its timing',23,ink,700)
text(44,190,'Helpful corrections across both simulated bodies',18)
for j,(name,idx) in enumerate([('On time',0),('Rotated output',1),('20 ms late',3),('Copy cut',4)]):
    # The rotated-output control changes the action after training.
    y=229+46*j
    n=sum(d['late']['better'][idx] for d in block)
    t=sum(d['late']['n'] for d in block)
    text(44,y+6,name)
    rect(195,y-10,252,20,'#ebdfcc')
    rect(195,y-10,252*n/t,20,green if j==0 else red)
    text(461,y+6,f'{n:,} / {t:,}',17,ink,600)
text(44,421,'Rotation reshuffles the six motor outputs.',17)
text(44,447,'A cut leaves the movement unchanged.',17)
text(619,158,'2    Give each copy its own travel time',23,ink,700)
text(619,190,'Example from the swimmer, seed 947',18)
d=mixed[3]
assert d['seed']==947 and d['body']=='swim'
for j,title in enumerate(['Motor','Travel time','Selected tap']):
    text(619,234+j*42,title,17)
    for i in range(8):
        x=755+49*i
        v=[i,20*(2-d['expected'][i]),20*d['taps'][i]][j]
        rect(x,209+j*42,44,34,['#ebdfcc',red,green][j])
        text(x+22,233+j*42,v,18,ink if not j else pale,600,'middle')
text(619,365,'Times in milliseconds. Each selected tap fills the gap',17)
text(619,389,'between arrival and the 40 ms sensory memory.',17)
text(619,431,f"{sum(d['recovered'] for d in mixed)} of 48 timings recovered across six runs",20,green,700)
rect(40,476,1120,126,'#eee4d3')
text(64,514,'Mixed delays    /    final test',20,ink,700)
for j,(label,body) in enumerate([('Anchored arm','ink'),('Swimmer','swim')]):
    subset=[d for d in mixed if d['body']==body]
    good,raw=[sum(d[key][0] for d in subset) for key in ('better','raw')]
    text(64,548+31*j,label,18,ink,700)
    text(250,548+31*j,f'{good} of 168 helped relative to no action',18,green,600)
    text(691,548+31*j,f'{raw} of 168 ended in the requested direction',18)
lines.append('</svg>')
(root/'docs/kraken/probe.svg').write_text('\n'.join(lines)+'\n')
