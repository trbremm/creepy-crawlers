"""Render measured nominal-density scores and the switch sweep."""
from pathlib import Path
import json
from statistics import mean

runs=json.loads(Path('scores.json').read_text())['runs']
sweep=json.loads(Path('sweep.json').read_text())
order=['same','space','time','both']
colors=['#768293','#116990','#ad5428','#007962']
names=['No stagger','Space','Time','Both']
ink='#142d40'
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="630" viewBox="0 0 1060 630"><title>Two wants on one Pascal tree</title><rect width="1060" height="630" fill="#fbf9f2"/><g font-family="Segoe UI, sans-serif">']
def label(x,y,s,size=17,c=ink,w=400):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{w}">{s}</text>')
def line(x,y,a,b,c,w=1):
    svg.append(f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{c}" stroke-width="{w}"/>')
label(42,56,'Two wants on one Pascal tree',34,w=700)
label(42,92,'256 paired signals   /   eight ticks per cycle   /   nonlinear tree   /   three frozen relay checkpoints at 1×',18)
line(42,119,1016,119,'#b4c4c8')
label(42,164,'How much does one want disturb the other?',20,w=600)
label(42,198,'Mean RMS leakage, both channels',16)
for i,arm in enumerate(order):
    v=mean(mean(r['leak']) for r in runs if r['nonlinear'] and r['arm']==arm and not r['switch'] and r['density']==1)
    y=265+i*63
    label(42,y+6,names[i],18,colors[i],600)
    line(162,y,162+v*540,y,colors[i],18)
    label(175+v*540,y+6,f'{v:.3f}')
label(570,164,'When the second want changes mid-cycle',20,w=600)
label(570,198,'Leakage into the first want by switch tick',16)
for n in range(4):
    y=472-76*n
    line(614,y,998,y,'#ced8d7')
    label(566,y+5,f'{n*.04:.2f}',14)
for i in range(7):
    label(609+64*i,498,str(i+1),15)
for j in (1,2,3):
    vals=[mean(r['leak'] for r in sweep if r['arm']==order[j] and r['path']=='tree' and r['stage']!='analog' and r['cut']==i) for i in range(1,8)]
    for i,v in enumerate(vals):
        x,y=614+i*64,472-1900*v
        if i:line(x-64,472-1900*vals[i-1],x,y,colors[j],3)
        svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{colors[j]}"/>')
label(42,531,'Right panel uses the three staggered arrangements. Lower is better in both panels.',16)
line(42,552,1016,552,'#b4c4c8')
label(42,596,'At tick 2, adding a spatial offset cuts timing-only leakage from 0.109 to 0.030.',21,ink,600)
Path('../../../docs/volume/pascal-modes.svg').write_text(''.join(svg)+'</g></svg>\n',encoding='utf8')
