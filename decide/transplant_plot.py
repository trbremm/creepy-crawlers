"""Draw the two causes of death and the score from the paired transplant."""
from pathlib import Path
import json
import sys

folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/"results/attention_gates/transplant"
s = json.loads((folder/"summary.json").read_text())
n = len(json.loads((folder/"scores.json").read_text())["worlds"])*2
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="430" viewBox="0 0 1000 430">',
       '<title>Gate transplant outcomes in the meadow</title>',
       '<rect width="1000" height="430" fill="#faf8ef"/><g font-family="Segoe UI, sans-serif" fill="#17323a">']


def text(x,y,value,size=15,weight=400,color="#17323a"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>')


text(32,44,"Which gate changes the creature's fate?",26,650)
text(32,73,"Seed 29    /    128 matched worlds on each of two boards    /    120 seconds per run")
for x,name in ((32,"Arm"),(93,"Flee"),(181,"Rest"),(290,"Outcomes in 256 runs"),(790,"Food/run"),(892,"Points/run")):
    text(x,121,name,14,650)
palette = ("#ac4627","#e8bc5c","#166c65")
for i,(arm,roles) in enumerate(zip("ABCD",("Plain Plain","Spatial Plain","Plain Spatial","Spatial Spatial"))):
    y = 161+52*i
    text(32,y,arm,18,650)
    for x,label in zip((93,181),roles.split()):
        text(x,y,label)
    x = 290
    a,b = (int(s[name]["totals"][i]) for name in ("caught","starved"))
    for j,(count,color) in enumerate(zip((a,b,n-a-b),palette)):
        width = count*465/n
        svg.append(f'<rect x="{x}" y="{y-21}" width="{width}" height="31" fill="{color}"/>')
        if width>17:
            text(x+width/2-4*len(str(count)),y,str(count),14,600,"#17323a" if j==1 else "white")
        x += width
    for x,name in ((790,"eaten"),(892,"points")):
        text(x,y,format(s[name]["means"][i],".2f"),16,600)
for i,(label,col) in enumerate(zip(("Caught","Starved","Survived"),palette)):
    x = 290+i*147
    svg.append(f'<rect x="{x}" y="352" width="14" height="14" fill="{col}"/>')
    text(x+21,364,label,14)
text(32,405,"Each food item adds one point. Either cause of death costs five points.",14)
(folder/"outcomes.svg").write_text("\n".join(svg+["</g></svg>"]),encoding="utf-8")
