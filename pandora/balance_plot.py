"""Small static figure from the matched floor audit, in actual elapsed time."""
from .braid_report import ROOT,records


def chart(rows):
    x=lambda r:70+r['t']*110
    y=lambda v:299-v*1000
    art=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="396" viewBox="0 0 800 396">',
         '<title>Yang 2011 — velocity difference after a shove</title>',
         '<rect width="800" height="396" fill="#faf8ef"/>',
         '<g font-family="system-ui,sans-serif" fill="#172f39">',
         '<text x="34" y="34" font-size="21" font-weight="bold">Yang after a shove · simulation 2011</text>',
         '<text x="34" y="60" font-size="14">Velocity difference from the undisturbed copy (cm/s)</text>']
    for tick in range(0,21,5):
        h=y(tick/100)
        art.append(f'<path d="M70 {h} H765" stroke="#d7d9d4"/><text x="40" y="{h+5}">{tick}</text>')
    for t in range(7):
        art.append(f'<text x="{70+110*t}" y="322" text-anchor="middle">{t} s</text>')
    for key,color,label,pos,dash in [
            ('gap','#b74923','Live feedback',36,'none'),
            ('swap','#007875','One command exchanged',256,'6 4'),
            ('passive','#334168','Repeated commands',555,'2 5')]:
        pts=' '.join(f'{x(r):.2f},{y(r[key]):.3f}' for r in rows)
        art.append(f'<g stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-dasharray="{dash}" fill="none"><polyline points="{pts}"/><path d="M{pos} 360 h36"/></g>')
        art.append(f'<text x="{pos+46}" y="365" font-size="14">{label}</text>')
    art.append('</g></svg>')
    return '\n'.join(art)+'\n'


if __name__=='__main__':
    data=records(ROOT/'yang-2011.jsonl')
    assert len(data)==64 and all(r['sample']==i+1 for i,r in enumerate(data))
    (ROOT/'yang-2011.svg').write_text(chart(data),encoding='utf8')
