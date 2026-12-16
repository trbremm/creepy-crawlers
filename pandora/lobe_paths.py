"""Draw the true center paths. Only the evaluator sees positions."""
from pathlib import Path
import gzip
import json
import numpy as np

P=Path(__file__).resolve().parents[1]/"frankenbolt-lobes"
LABELS={"serial":"Original chain","silent":"Both silent","shared":"Both hear velocity",
        "one":"One hears velocity","axes":"One axis each","mirror":"One reflects y",
        "opposed":"Opposite velocities","mixed":"Velocity and acceleration","accel":"Both hear acceleration"}
COLORS=("#2c6866","#b04421","#684392")


def draw(folder=P,labels=LABELS,title="Frankenbolt  /  Two lobes in a noisy box"):
    stats=json.loads((folder/"results.json").read_text())
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1230" height="960" viewBox="0 0 1230 960">',
         '<rect width="100%" height="100%" fill="#fff5df"/>',
         '<g fill="#4a2d1f" font-family="Segoe UI, sans-serif">']
    def text(x,y,s,size=16,style=""):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" {style}>{s}</text>')
    text(42,53,title,34,'font-family="Georgia, serif"')
    text(42,87,"30 seconds from rest    ·    cross marks the start    ·    dots mark the finish    ·    same scale throughout",18)
    for k,color in enumerate(COLORS):
        text(877+105*k,52,f"Seed {(11,29,47)[k]}",17,f'fill="{color}"')
    for i,(name,title) in enumerate(labels.items()):
        x=42+i%3*396
        y=157+i//3*262
        text(x,y-20,title,21,'font-weight="600"')
        svg.append(f'<g transform="translate({x},{y})"><rect width="342" height="162" fill="#fffaee" stroke="#996b47" stroke-width="1.5"/>')
        paths=[]
        for seed,color in zip((11,29,47),COLORS):
            key=f"{name}-{seed}-1"
            with gzip.open(folder/(key+".json.gz")) as f:
                a=np.array(json.load(f))
            pos=a[:,:2]
            paths.append(stats[key]['path_mm'])
            d=(pos-[.036,.144])*[1500,-1500]
            xy=" ".join(f"{u:.2f},{v:.2f}" for u,v in d)
            svg.append(f'<polyline points="171,81 {xy}" fill="none" stroke="{color}" stroke-width="2.1" opacity=".8" stroke-linejoin="round"/>')
            svg.append(f'<circle cx="{d[-1,0]}" cy="{d[-1,1]}" r="4.3" fill="{color}" stroke="#fff5df"/>')
            near=np.min(np.minimum(pos-[.036,.036],[.264,.144]-pos),axis=1)<.001
            print(name,seed,round(paths[-1]),np.round(stats[key]["delta_mm"],1),round(100*near.mean()),
                  round(stats[key]["alignment"],2),round(stats[key]['reversals'],2))
        svg.append('<path d="M165 81h12M171 75v12" stroke="#432618" stroke-width="2"/></g>')
        text(x,y+189,"Travel    "+"   /   ".join(f"{v:.0f}" for v in paths)+" mm",16)
    text(42,934,"Frames show where the ball’s center can go inside a 300 × 180 mm box. Distances follow seed order.",17)
    (folder/'paths.svg').write_text('\n'.join(svg+['</g></svg>']),encoding='utf8')


if __name__=="__main__":
    import sys
    if "--inertial" in sys.argv:
        draw(P.parent/"frankenbolt-inertial", dict(LABELS,serial="Single chain",shared="Shared estimate",
             one="One gets the estimate",mirror="Reflect one estimate in y",opposed="Opposite estimates",
             mixed="Estimate and acceleration"),"Frankenbolt  /  Inferring velocity from acceleration")
    else:
        draw()
