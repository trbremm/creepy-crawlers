"""External counterfactual diagnostic. No transport to the animal."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def main(folder):
    pairs = [json.loads(gzip.decompress((folder/f'pair{i}.json.gz').read_bytes()))['rows'] for i in range(3)]
    def matrix(i,t,v,h):
        rows = [r for r in pairs[i] if r['at']==t and r['v']==v]
        assert [r['source'] for r in rows]==list(range(8))
        return np.array([r['dx'][h] for r in rows])
    source, target = np.indices((8,8))
    offset=(target-source)%8
    mask=offset!=0
    evidence=[]
    for h in (1,2,4,8):
        for i in range(3):
            m=-np.mean([matrix(j,600,-.9,h) for j in range(3) if j!=i],axis=0)
            test=np.array([matrix(i,t,.9,h) for t in (900,1200)])
            kernel=np.array([m[offset==d].mean() for d in range(8)])
            candidates=dict(persistence=np.zeros_like(m), exact=m, offset=kernel[offset],
                            wrong=m[source,(source+3*offset)%8], common=np.full_like(m,m[mask].mean()))
            mse={k:float(np.mean((test-f)[:,mask]**2)) for k,f in candidates.items()}
            evidence.append(dict(held=i,ms=h*20,train=m.tolist(),test=test.tolist(),mse=mse))
            print(h,i,*[round(x,7) for x in mse.values()])
    (folder/'held.json').write_text(json.dumps(evidence,indent=2,allow_nan=False)+'\n')
    draw(folder,pairs,evidence)


def draw(folder,pairs,evidence):
    data=json.loads((folder/'comparison.json').read_bytes())['maps']['live0.01']['hist']
    hits=np.array(data)[:,:,0]
    effects=np.array([r['dx'][1] for rows in pairs for r in rows if r['v']>0]).reshape(-1,8,8).mean(0)
    ink='#392c25'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="570" viewBox="0 0 1280 570">',
         '<rect width="100%" height="100%" fill="#fff9ee"/>']
    def label(x,y,s,size=15,color=ink,anchor='start',weight=400):
        svg.append(f'<text font-family="Arial,sans-serif" x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{size}" fill="{color}">{s}</text>')
    label(35,47,'Where a joint disturbance travels',32,weight=700)
    label(35,80,'Rows show the disturbed arm. Columns show the responding arm. The source joint is omitted.',18)
    for x,z,title,limit in [(60,hits,'By 2 ms   /   hits out of 18',18),(465,effects*1000,'At 20 ms   /   change in mrad/s',60)]:
        label(x,127,title,19,weight=700)
        for i in range(8):
            label(x-20,187+41*i,i,anchor='middle')
            label(x+20+41*i,153,i,anchor='middle')
            for j in range(8):
                if i==j:continue
                v=z[i,j]
                opacity=min(1,abs(v)/limit)
                color='#186368' if v<0 else '#974523'
                svg.append(f'<rect x="{x+j*41}" y="{161+i*41}" width="40" height="40" fill="{color}" opacity="{opacity:.4f}"/>')
                label(x+20+j*41,187+i*41,round(v),15,'white' if opacity>.63 else ink,'middle')
    label(851,127,'Held-out error   /   RMSE in mrad/s',19,weight=700)
    for v in range(0,41,10):
        y=416-6*v
        label(878,y+5,v,14,anchor='end')
        svg.append(f'<path d="M886 {y}h345" stroke="#dacabc"/>')
    for j,h in enumerate([20,40,80,160]):
        label(900+j*105,440,str(h)+' ms',14,anchor='middle')
    for k,(key,title,color) in enumerate([('persistence','No change','#896b51'),('common','One shared mean','#b75e37'),
                                         ('offset','Ring offset','#8d819b'),('exact','Joint pair','#12686b')]):
        ys=1000*np.sqrt(np.array([r['mse'][key] for r in evidence]).reshape(4,3).mean(1))
        points=' '.join(f'{900+j*105},{416-v*6:.2f}' for j,v in enumerate(ys))
        svg.append(f'<polyline points="{points}" stroke="{color}" fill="none" stroke-width="3"/>')
        for j,v in enumerate(ys):
            svg.append(f'<circle cx="{900+j*105}" cy="{416-v*6:.2f}" r="4" fill="{color}"/>')
        label(890+160*(k%2),470+24*(k//2),title,16,color,weight=700)
    label(35,539,'Hits require a change above 0.01 rad/s. Signed changes use positive kicks. The held-out maps use externally paired trials.',17)
    (folder/'map.svg').write_text('\n'.join(svg+['</svg>'])+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
