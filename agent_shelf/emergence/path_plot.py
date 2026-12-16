"""Draw the worst-time continuation success by location along each chord."""
from .plot import color, HERE
import json


def draw(data):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="445" viewBox="0 0 1160 445">',
           '<title>Moving one end by a zero opens a path</title>',
           '<rect width="1160" height="445" fill="#fff9ee"/>']
    def label(x,y,t,size=16,weight=400,anchor="middle"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Segoe UI, sans-serif" font-weight="{weight}" font-size="{size}" fill="#432f25">{t}</text>')
    def rect(x,y,w,h,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    label(30,46,"One extra zero changes the crossing",30,650,"start")
    label(30,80,"Each strip runs from the first state to the second. Colour shows how often every subsequent answer stayed correct.",17,400,"start")
    for j,k in enumerate(("00","10","01","11")):
        y = 141+j*56
        a,b = "001"+"0"*int(k[0]),"010"+"0"*int(k[1])
        label(30,y+26,f"{a}  →  {b}",18,600,"start")
        for i,(seed,record) in enumerate(data.items()):
            x = 186+i*158
            if j==0:
                label(x+65,123,"Seed "+seed,16,600)
            for u,n in enumerate(record[k]["all_steps"]):
                rect(x+2*u,y,2,38,color(n/4096))
    label(30,397,"4,096 continuations per point, 29 cues each",17,600,"start")
    for x in range(101):
        rect(492+3*x,382,3,16,color(x/100))
    for x,t in ((492,"0%"),(642,"50%"),(795,"100%")):
        label(x,420,t,15)
    label(1128,397,"65 positions per strip",16,400,"end")
    return "\n".join(out+["</svg>"])+"\n"


if __name__=="__main__":
    data = json.loads((HERE/"path_long.json").read_text())
    (HERE/"paths.svg").write_text(draw(data),encoding="utf-8")
