from pathlib import Path
import json
from statistics import mean

data=json.loads(Path('transfer.json').read_text())
jumps=json.loads(Path('adaptive.json').read_text())
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="650" viewBox="0 0 1120 650"><title>Phase recovery and message identity</title><rect width="1120" height="650" fill="#fbf8f0"/><g font-family="Segoe UI,sans-serif">']
ink='#152f40'
teal='#047766'
orange='#b84b23'
def text(x,y,t,s=17,c=ink,w=400):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{s}" font-weight="{w}">{t}</text>')
def line(x,y,u,v,c='#d8d4c9',w=1):
    svg.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{w}"/>')
def plot(x,y,dx,dy,values,c):
    for j,n in enumerate(values):
        if j:line(x+(j-1)*dx,y-dy*values[j-1],x+j*dx,y-dy*n,c,3)
        svg.append(f'<circle cx="{x+j*dx}" cy="{y-dy*n}" r="4" fill="{c}"/>')
text(44,55,'Keeping two wants distinct as their timing drifts',32,ink,700)
text(44,94,'One shared Pascal tree   /   eight ticks per cycle   /   existing two-way relay counters',19)
line(44,119,1070,119)
text(45,163,'How long does a 30° jump take to settle?',21,ink,600)
text(590,163,'Does delaying one update prevent a swap?',21,ink,600)
text(45,196,'Mean carrier error in degrees, three fresh streams')
text(590,196,'Passing streams out of 12, second want delayed')
for j in range(4):
    y=462-72*j
    for x,dx,num in [(85,420,j*10),(636,408,j*4)]:
        line(x,y,x+dx,y)
        text(x-34,y+5,num,15)
for j in range(0,17,4):text(80+j*420/16,491,j,15)
for j in range(9):text(631+j*51,491,j,15)
for method,c in [('adaptive',teal),('cut',orange)]:
    rs=[r for r in jumps if r['method']==method and r['seed']>30000 and r['case']=='step30']
    plot(85,462,420/16,7.2,[mean(r['phase'][48+j] for r in rs) for j in range(17)],c)
for sm,c in [(False,teal),(True,orange)]:
    rs=[r for r in data if r['side']==1 and r['smooth']==sm]
    plot(636,462,51,18,[sum(max(r[f's{k}']['rms'] for k in range(1,4))<.15 for r in rs if r['ticks']==j) for j in range(9)],c)
text(85,525,'Cycles since jump')
text(636,525,'Relative delay in ticks during the first 40 cycles')
text(85,563,'With velocity memory',17,teal,600)
text(315,563,'Without',17,orange,600)
text(636,563,'Random steps',17,teal,600)
text(852,563,'Smooth changes',17,orange,600)
line(44,583,1070,583)
text(44,619,'Right panel scores only the next 88 cycles, after both channels resume independent updates with no delay.',17)
Path('../../../docs/volume/pascal-lock.svg').write_text(''.join(svg)+'</g></svg>\n',encoding='utf8')
