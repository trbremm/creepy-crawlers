"""Draw the measured sheets, with the original history in each corner."""
import json
from pathlib import Path

HERE = Path(__file__).parent


def color(p):
    orange,cream,blue = (163,52,16),(255,237,196),(13,101,103)
    a,b,w = (orange,cream,2*p) if p<.5 else (cream,blue,2*p-1)
    return "#%02x%02x%02x"%tuple(round(x+w*(y-x)) for x,y in zip(a,b))


def draw(data):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="610" viewBox="0 0 1180 610">',
           '<title>Survival of parity between four learned states</title>',
           '<rect width="1180" height="610" fill="#fff9ee"/>']
    def label(x,y,t,size=16,weight=400,anchor="middle"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Segoe UI, sans-serif" font-weight="{weight}" font-size="{size}" fill="#432f25">{t}</text>')
    def rect(x,y,w,h,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    label(45,46,"Between states that give the same answer",30,650,"start")
    label(45,80,"Each corner is a real state. Interior points mix them before the same 128 continuations.",18,400,"start")
    for j,key in enumerate(("even","odd")):
        top = 149+j*206
        label(45,top+66,key.capitalize(),22,650,"start")
        label(45,top+89,"histories",16,400,"start")
        for i,(seed,row) in enumerate(data.items()):
            left = 140+i*174
            if not j:
                label(left+75,119,"Seed "+seed,17,600)
            g = row[key]["grid"]
            for y,line in enumerate(g):
                start = 0
                for x,v in enumerate(line):
                    if x==len(line)-1 or v!=line[x+1]:
                        rect(left+6*start,top+6*y,6*(x+1-start),6,color(v))
                        start = x+1
            for k,history in enumerate(row[key]["indices"]):
                label(left+(137 if k%2 else 13),top+(168 if k>=2 else -5),format(history,"03b"),13,600)
            if j and seed in ("442","446"):
                out.append(f'<path d="M{left+69},343 h12 l-6,9 Z" fill="#a33410"/>')
    label(45,563,"Correct after 29 more cues",17,600,"start")
    for x in range(101):
        rect(275+3*x,548,3,16,color(x/100))
    for x,t in ((275,"0%"),(425,"50%"),(578,"100%")):
        label(x,587,t,15)
    label(625,562,"Triangles mark the tested midpoint of 001 and 010.",16,400,"start")
    return "\n".join(out+["</svg>"])+"\n"


if __name__=="__main__":
    data = json.loads((HERE/"sheets.json").read_text())
    (HERE/"sheets.svg").write_text(draw(data),encoding="utf-8")
