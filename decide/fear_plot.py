"""Response curves at fixed drive levels next to fresh live outcomes."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(__file__).parent/"results/attention_gates"
out = Path(sys.argv[1]) if len(sys.argv)>1 else root/"fear_cross"
s = json.loads((out/"summary.json").read_text())
d = json.loads((root/"bias_probe.json").read_text())
plain, spatial = [np.array(p["curve"])[:,0] for p in d["probes"]
                  if p["seed"]==29 and p["penalty"]==(p["kind"]=="spatial")]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="492" viewBox="0 0 1040 492">',
       '<title>Four flee responses and their live outcomes</title>',
       '<rect width="1040" height="492" fill="#fbfaf4"/><g font-family="Segoe UI, sans-serif" fill="#17323a">']


def text(x,y,value,size=15,weight=400,color="#17323a"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>')


def rect(x,y,w,h,c):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')


text(32,44,"How much does the flee signal change when fear rises?",26,650)
text(32,72,"Seed 29    /    plain rest gate throughout    /    128 fresh worlds on each of two boards")
text(32,115,"Flee command at fixed drives",18,650)
text(444,115,"Live outcomes in 256 runs per pairing",18,650)
for v in [0,.5,1]:
    rect(60,369-204*v,312,1,"#d4d7cf")
    text(32,374-204*v,f"{v:g}")
    text(56+312*v,395,f"{v:g}")
text(192,420,"Fear")
for x,name in ((448,"Arm"),(493,"Baseline"),(576,"Response"),(687,"Outcomes"),(943,"Life (s)")):
    text(x,150,name,14,650)
palette = ("#a34027","#e9b755","#117767")
for i,(base,response) in enumerate(((plain,plain),(spatial,plain),(plain,spatial),(spatial,spatial))):
    y = 188+i*55
    curve = (base[0]+response-response[0]).clip(0,1)
    color = ("#235394","#b44f0d","#804594","#187358")[i]
    points = " ".join(f"{60+312*f},{369-204*r}" for f,r in zip(d["fear"],curve))
    svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3.5" fill="none"/>')
    label = "ABCD"[i]
    j = (6,2,8,7)[i]
    text(54+312*d["fear"][j],369-204*curve[j]-9,label,16,700,color)
    text(450,y,label,18,700,color)
    text(493,y,"Spatial" if i%2 else "Plain")
    text(576,y,"Weak" if i>1 else "Strong")
    x = 686
    a,b = (int(s[name]["totals"][i]) for name in ("caught","starved"))
    for j,(count,c) in enumerate(zip((a,b,256-a-b),palette)):
        width = count*240/256
        rect(x,y-20,width,29,c)
        if width>16:
            text(x+width/2-3.7*len(str(count)),y,str(count),13,600,"#17323a" if j==1 else "white")
        x += width
    text(943,y,format(s["life"]["means"][i],".1f"))
for i,label in enumerate(("Caught","Starved","Survived")):
    x = 578+i*120
    rect(x,398,13,13,palette[i])
    text(x+19,410,label,14)
text(32,464,"Left curves hold hunger at 0.5, fatigue at 0.9 and the rest latch on. Right bars use each creature's changing sensations.",14)
(out/"fear_outcomes.svg").write_text("\n".join(svg+["</g></svg>"]),encoding="utf-8")
