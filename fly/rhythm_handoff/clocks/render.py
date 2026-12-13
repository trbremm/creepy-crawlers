"""Render the first 12 common cycles of the first untouched random history."""
from oscillator import load_pair
from pathlib import Path
import numpy as np

ink='#1c3542'
colors=['#017366','#a94a24']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="716" viewBox="0 0 1100 716"><title>Two wants develop their own update rhythms</title><rect width="1100" height="716" fill="#fbf8ef"/><g font-family="Segoe UI,sans-serif">']
def label(x,y,s,size=17,c=ink,w=400):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{w}">{s}</text>')
def line(x,y,u,v,c='#d7d9cf',w=1):
    svg.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{w}"/>')
label(44,54,'One input, two clocks',34,ink,700)
label(44,91,'Both wants receive the same values. Each pair learned when to sample them in a separate training run.',18)
label(44,122,'First 96 ticks of test stream 81201    /    each vertical band spans one eight-tick carrier cycle',16)
left=185
for j in range(13):
    x=left+j*72
    if j%2==0 and j<12:
        svg.append(f'<rect x="{x}" y="158" width="72" height="437" fill="#edf0e6"/>')
    line(x,158,x,595)
    label(x-5,621,str(j*8),14)
values=np.random.default_rng(81201).uniform(-1,1,(128,2))[:12,0]
label(44,210,'Shared input',17,ink,600)
line(left,202,left+864,202)
for i,v in enumerate(values):
    x=left+72*i
    y=202-38*v
    if i:line(x,202-38*values[i-1],x,y,ink,2)
    line(x,y,x+72,y,ink,2.5)
for seed in range(1,4):
    h=290+(seed-1)*115
    label(44,h+24,'Run '+str(seed),18,ink,600)
    cs=load_pair(seed)
    for j,c in enumerate(cs):
        y=h+38*j
        label(146,y+6,'AB'[j],17,colors[j],700)
        line(left,y,left+864,y)
        for t,v in enumerate(np.repeat(values,8)):
            prev=c.value
            actual,fire=c.step(float(v))
            if fire:
                x=left+9*t+4.5
                if prev!=actual:
                    line(x,y-11,x,y+11,colors[j],4)
                else:
                    svg.append(f'<circle cx="{x}" cy="{y}" r="2" fill="{colors[j]}"/>')
label(44,677,'Tall marks show a new value reaching the tree. Dots show the clock sampling an unchanged value.',18)
Path('../../../docs/volume/want-clocks.svg').write_text(''.join(svg)+'</g></svg>\n',encoding='utf8')
