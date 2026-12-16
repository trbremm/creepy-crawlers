"""Render one paired simulation as a dependency-free SVG."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]/"frankenbolt-spark-adaptive"
traces={r["mode"]:r["rows"] for r in json.loads((root/"lives.json").read_bytes()) if r["seed"]==2701}
out=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="510" viewBox="0 0 900 510">',
     '<title>Spark motor command and simulated speed through added drag, seed 2701</title>',
     '<rect width="900" height="510" fill="#faf6ed"/>',
     '<g font-family="system-ui,sans-serif" fill="#33241a">']
def label(x,y,txt,size=14,color="#33241a",align="start"):
    out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}">{txt}</text>')
def x(k):
    return 85+k*3.7
label(38,42,"Spark on a sticky patch",28)
label(38,70,"Simulated run 2701   /   10 observations per second")
label(565,70,"Adaptive effort",16,"#006958")
label(727,70,"Fixed effort",16,"#a44621")
out.append(f'<rect x="{x(64)}" y="97" width="{72*3.7}" height="347" fill="#ebddbd"/>')
label(x(100),116,"ADDED DRAG",12,align="middle")
for top,key,title,hi in [(140,"applied","Motor command",45),(314,"speed","Speed in cm/s",3)]:
    label(38,top-16,title,16)
    for i in range(4):
        y=top+126-i*42
        label(70,y+5,str(int(hi*i/3)),align="end")
        out.append(f'<path d="M85 {y}h770" stroke="#d7ccbc"/>')
    for mode,color in [('fixed','#a44621'),('adaptive','#006958')]:
        pts=' '.join(f'{x(j):.1f},{top+126-126*r[key]*(100 if key=="speed" else 1)/hi:.2f}' for j,r in enumerate(traces[mode]))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.4" stroke-linejoin="round"/>')
for k in range(0,201,40):
    label(x(k),466,str(k//10),align="middle")
label(470,494,"Elapsed seconds",align="middle")
out.append('</g></svg>')
(root/'effort.svg').write_text('\n'.join(out)+'\n',encoding='utf-8')
