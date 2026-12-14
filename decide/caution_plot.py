"""Plot the frozen history test and the corresponding paired live scores."""
import json
from pathlib import Path
import sys
import numpy as np

out = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/"results/attention_gates/adaptive"
probe = json.loads((out/"probe.json").read_text())
s = json.loads((out/"summary.json").read_text())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="990" height="465" viewBox="0 0 990 465">',
       '<title>Recent fear and the effect of memory on meadow points</title>',
       '<rect width="990" height="465" fill="#faf9f2"/><g font-family="Segoe UI, sans-serif" fill="#17323a">']


def text(x,y,value,size=14,weight=400,color="#17323a"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>')


def line(x,y,x2,y2,c="#d6dbd6",w=1):
    svg.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{c}" stroke-width="{w}"/>')


def dot(x,y,c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>')


text(32,42,"The regulator used its memory. Did that help?",25,650)
text(32,74,"Three frozen training starts on the same pair of transformer gates")
text(32,122,"Change in caution with more past fear",17,650)
text(520,122,"Live points per run",17,650)
text(32,149,"Earlier hunger",13)
text(520,149,"History input",13)
colors = ("#21688b","#b34819")
for x,labels in [(160,("0.08","0.18")),(637,("Live","Held at mean"))]:
    for j,label in enumerate(labels):
        dot(x+115*j,145,colors[j])
        text(x+12+115*j,150,label)
for v in (-.04,0,.04,.08):
    x = 245+2450*v
    line(x,184,x,342,"#798c85" if not v else "#d6dbd6")
    text(x-14,367,format(v,".2f"))
for v in (6.5,7,7.5,8):
    x = 620+190*(v-6.5)
    line(x,184,x,342)
    text(x-10,367,str(v))
x = 620+190*(s["points"]["means"][1]-6.5)
line(x,184,x,342,"#53645b",2)
text(x-55,176,"Midpoint 7.93",13)
for i,seed in enumerate(probe["seeds"]):
    y = 213+i*51
    text(32,y+4,f"Seed {seed}")
    text(520,y+4,f"Seed {seed}")
    raw = np.array(probe["readings"])[3+i,:,2]
    for xs in (245+2450*(raw[2:]-raw[:2]),620+190*(np.array(s["points"]["means"])[[3+i,6+i]]-6.5)):
        line(xs[0],y,xs[1],y,"#899b97",2)
        for j,pos in enumerate(xs):
            dot(pos,y,colors[j])
text(32,407,"Left shows changes in the share of the spatial baseline with the last second of inputs held identical.")
text(32,432,"Right averages 64 fresh worlds on each of two boards. The vertical line shows the fixed midpoint control.")
(out/"memory.svg").write_text("\n".join(svg+["</g></svg>"]),encoding="utf-8")
