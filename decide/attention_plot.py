"""Three matched fear sweeps, drawn from the frozen probe."""
from pathlib import Path
import json
import os

out = Path(__file__).parent / "results" / os.environ.get("GATE_RUN","attention_gates")
data = json.loads((out/"bias_probe.json").read_text())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="438" viewBox="0 0 1000 438">',
       '<title>Flee gate sensitivity to fear in three paired training starts</title>',
       '<rect width="1000" height="438" fill="#fcfbf6"/>',
       '<g font-family="Segoe UI, sans-serif" fill="#183138">']


def text(x,y,value,size=14,weight=400,color="#183138"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>')


def line(x,y,x2,y2,c,w=1):
    svg.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{c}" stroke-width="{w}"/>')


text(40,40,"Does the flee gate still hear fear?",26,650)
text(40,68,"Fixed inputs across the sweep     /     hunger 0.5     /     fatigue 0.9     /     rest latch on",15)
for i,(c,name) in enumerate([("#69777a","Teacher"),("#126d98","Plain attention"),("#bc4620","Spatial attention")]):
    x = 42+i*204
    line(x,101,x+28,101,c,3)
    text(x+36,106,name)
for j,seed in enumerate((11,29,47)):
    x = 60+j*315
    text(x,150,f"Seed {seed}",18,650)
    for v in (0,.5,1):
        y = 357-v*180
        line(x,y,x+250,y,"#c7ccc7")
        text(x-28,y+4,f"{v:g}")
        text(x+250*v-4,379,f"{v:g}")
    curves = [data["teacher"]] + [p["curve"] for p in data["probes"]
              if p["seed"]==seed and p["penalty"]==(p["kind"]=="spatial")]
    for col,curve in zip(("#69777a","#126d98","#bc4620"),curves):
        points = " ".join(f"{x+250*f},{357-180*pair[0]:.2f}" for f,pair in zip(data["fear"],curve))
        dash = 'stroke-dasharray="4 4"' if curve==curves[0] else ""
        svg.append(f'<polyline points="{points}" stroke="{col}" stroke-width="3" {dash} fill="none"/>')
    if seed==29:
        text(x+10,282,"0.354",15,650,"#bc4620")
text(40,414,"Horizontal axis shows fear. Vertical axis shows the flee command. Each line connects 11 frozen-model readings.",14)
(out/"fear.svg").write_text("\n".join(svg+["</g></svg>"]),encoding="utf-8")
