"""Plot actual held-out decisions, without interpolating unseen observations."""
from pathlib import Path
import gzip
import json

root=Path("kraken/results")
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">',
     '<title>One swimmer, two ways to sense a second pulse</title>',
     '<rect width="1200" height="630" fill="#faf2dd"/>']


def label(x,y,s,size=18,color='#452f24',bold=False):
    style='bold' if bold else 'normal'
    svg.append(f'<text x="{x}" y="{y}" font-family="Segoe UI, sans-serif" font-weight="{style}" font-size="{size}" fill="{color}">{s}</text>')


label(45,40,'KRAKEN    /    INQUIRY     &#8226;     SEED 631     /     1,200 DECISIONS PER PANEL',16,'#855027',True)
label(43,91,'A different measurement changes the questions',40,bold=True)
label(45,127,'Each dot is the same first sight in both panels. Colour shows what the reader chose to measure next.',21)
colors=['#867869','#b04420','#006e70']
for left,mode,title,ports in [(72,'repeat','Relative motion',['2 minus 5','7 minus 6']),(650,'remove','Single arms',['arm 2','arm 7'])]:
    rows=json.load(gzip.open(root/f'inquiry-{mode}/run631.json.gz'))['rows']
    score=json.loads((root/f'inquiry-{mode}/scores.json').read_bytes())[0]
    label(left,177,title,25,bold=True)
    label(left+315,177,f"Net   {score['net']:.1f}",22,bold=True)
    for i,word in enumerate(['skip']+ports):
        count=sum(r['ask']==i-1 for r in rows)
        label(left+i*154,210,f'{word}  {count}',17,colors[i],True)
    for j in (0,20,40):
        y=478-4.4*j
        svg.append(f'<path d="M{left} {y}h465" stroke="#dac9ab"/>')
        label(left-31,y+5,j,14)
    for j in (0,50,100,150):
        x=left+2.7*j
        label(x-7,533,j,15)
        svg.append(f'<path d="M{x} 231V510" stroke="#e2d4b8"/>')
    for r in sorted(rows,key=lambda r:r['ask']):
        u,v=r['x']
        svg.append(f'<circle cx="{left+2.7*u:.1f}" cy="{478-4.4*(u-v):.1f}" r="2.8" opacity=".69" fill="{colors[r["ask"]+1]}"/>')
    label(left,565,'First reading on arm 5   &#8594;',17)
label(45,606,'Height shows arm 5 minus arm 6 at the first pulse (mrad/s). Each second reading costs 0.1 correct answers.',18)
Path('docs/kraken/inquiry.svg').write_text('\n'.join(svg+['</svg>'])+'\n',encoding='utf8')
