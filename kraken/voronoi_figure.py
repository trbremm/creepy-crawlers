"""Clip true Voronoi and power cells in the plane of the first observation."""
import json
import numpy as np
from voronoi import DATA, OUT, HERE, trials


def clip(poly,a,b):
    if not poly:return []
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        u,v=a@p-b,a@q-b
        if u<=0:out.append(p)
        if (u<=0)!=(v<=0):out.append(p+(q-p)*u/(u-v))
    return out


def cell(s,w,i):
    poly=list(np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]]))
    d=(s*s).sum(1)+w
    for j in range(len(s)):
        if j!=i:poly=clip(poly,2*(s[j]-s[i]),d[j]-d[i])
    return np.array(poly)


def example():
    data=json.loads(DATA.read_bytes())
    first=next(f for f in data if f['held']==1 and f['ms']==20)
    later=next(f for f in data if f['held']==1 and f['ms']==80)
    for r in trials(first):
        if r['before'] or r['targeted'] or r['first']!=r['answer'] or r['actual']!=r['rival']:continue
        src,seen,q=r['src'],list(r['seen']),r['ask']
        sites=np.array(first['train'])[list(src)][:,seen]*1000
        x=np.array(first['test'])[r['t'],r['actual'],seen]*1000
        scale=np.ptp(sites,axis=0).max()*1.45
        offset=(sites.min(0)+sites.max(0)-scale)/2
        penalties=[np.zeros(4)]
        readings=[]
        for f in (first,later):
            val=f['test'][r['t']][r['actual']][q]*1000
            readings.append(val)
            penalties.append((1000*np.array(f['train'])[list(src),q]-val)**2)
        wins=[src[int(np.argmin(((sites-x)**2).sum(1)+w))] for w in penalties]
        if wins!=[r['first'],r['first'],r['actual']]:continue
        # Select a case where the plotted dot clears the decision edges.
        def clearance(penalty):
            d=((sites-x)**2).sum(1)+penalty
            w=d.argmin()
            return min((d[j]-d[w])/(2*np.linalg.norm(sites[j]-sites[w])*scale) for j in range(4) if j!=w)
        if min(map(clearance,penalties))<.035:continue
        pos=(x-offset)/scale
        centers=(sites-offset)/scale
        if np.min(np.minimum(pos,1-pos))<.08:continue
        if np.min(np.linalg.norm(pos-centers,axis=1))<.046:continue
        if min(np.linalg.norm(centers[i]-centers[j]) for i in range(4) for j in range(i))<.10:continue
        cells=[[cell(centers,w/scale**2,i) for i in range(4)] for w in penalties]
        if not all(len(p)>=3 for panel in cells for p in panel):continue
        if any(min(np.linalg.norm(p.mean(0)-pos) for p in panel)<.09 for panel in cells):continue
        report=dict(trial=r,sites=sites.tolist(),observation=x.tolist(),readings=readings,
                    penalties=[w.tolist() for w in penalties],winners=wins)
        (OUT/'example.json').write_text(json.dumps(report,indent=2)+'\n')
        return r,wins,cells,pos,centers,readings
    raise AssertionError('No legible example')


def draw():
    r,wins,cells,pos,centers,readings=example()
    print(r,wins,readings)
    ink='#36291f'
    colors=['#edc68d','#accfc4','#ddaea2','#c3c4dd']
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">',
           '<title>One question changes the boundary between two answers</title>',
           '<rect width="100%" height="100%" fill="#fff9ee"/>']
    def label(x,y,s,size=18,weight=400,anchor='start',color=ink):
        lines.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}">{s}</text>')
    label(45,48,'When should the Kraken ask again?',32,700)
    a,b=r['seen']
    label(45,84,f"Arm {r['actual']} was nudged. The black dot shows the same two readings in every panel. Each region names the best fitting source.",19)
    for n,panel in enumerate(cells):
        cx=46+388*n
        def xy(p):
            return cx+326*p[0],476-326*p[1]
        title='Two readings at 20 ms' if n==0 else f"Add arm {r['ask']} at {[0,20,80][n]} ms"
        label(cx,129,title,21,700)
        for j,poly in enumerate(panel):
            points=' '.join('%.3f,%.3f'%xy(p) for p in poly)
            lines.append(f'<polygon points="{points}" stroke="#634837" stroke-width="1.5" fill="{colors[j]}"/>')
            center=poly.mean(0)
            if np.linalg.norm(center-centers[j])<.075:
                away=center-centers[j]
                center+=away/max(np.linalg.norm(away),1e-8)*.07
            x,y=xy(center)
            label(x,y+7,r['src'][j],23,700,'middle')
        for p in centers:
            x,y=xy(p)
            lines.append(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="#483e31" stroke-width="1.5"/>')
        x,y=xy(pos)
        lines.append(f'<circle cx="{x}" cy="{y}" r="8" fill="#141313" stroke="white" stroke-width="2"/>')
        label(cx,510,f"Answer   /   arm {wins[n]}",22,700,color='#166256' if n==2 else '#944327')
    label(46,557,f"Each circle marks an expected pair of speed changes in arms {a} and {b}. The extra reading shifts the boundaries.",19)
    label(46,593,'Illustrative replay with a matching undisturbed trial. The animal did not choose the question.',17)
    (HERE.parent/'docs/kraken/voronoi.svg').write_text('\n'.join(lines+['</svg>'])+'\n')


if __name__=='__main__':draw()
