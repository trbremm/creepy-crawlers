"""Plot and verify the matched tentacle replay using only the standard library."""
import json
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1] / 'walk' / 'results'
data = json.loads((root / 'tentacle_change_pair.json').read_text())
rows = json.loads((root / 'tentacle_self_sense_soft.json').read_text())['trials']
for report in data['parts'].values():
    for r in report['scores']:
        s = r['scores']['shear']
        if r['mode'] == 'free':
            assert max(abs(s[k][1]) for k in ('load', 'release')) < .01
        else:
            assert s['load'][1]*r['side'] > s['late']
            assert -s['release'][1]*r['side'] > s['late']
            mate = next(m for m in report['scores'] if m['kind']==r['kind'] and
                        m['reach']==r['reach'] and m['mode']==r['mode'] and m['side']==-r['side'])
            assert mate['scores']['shear']['load'][1]*s['load'][1] < 0

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="680" viewBox="0 0 1120 680">',
       '<rect width="1120" height="680" fill="#fafaf6"/>',
       '<g font-family="Segoe UI, sans-serif" fill="#183344">']
def label(x,y,text,size=15,weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{text}</text>')

label(34,44,'What does a tentacle feel when the load comes off?',28,700)
label(34,76,'Single simulated hinge   /   Soft contact at 18 cm   /   20 ms samples   /   Frozen relay s2',17)
for row,(name,unit) in enumerate([('Command','radians'),('Actual bend','radians'),
                                  ('Local shear','strain'),('Change in shear','short − long')]):
    label(34,189+115*row,name,17,600)
    label(34,210+115*row,unit)
for j,(index,title,mode) in enumerate([(22,'Free bend','free'),(28,'Bend against stop','blocked'),
                                        (34,'Passive push','push')]):
    run=rows[index-18]
    assert run['mode']==mode and run['reach']==.18 and run['side']==1
    trace=run['trace']
    x=202+j*304
    label(x,119,title,19,600)
    obs=data['parts']['twoway_s2']['examples'][str(index)]
    signals=[[f[k] for f in trace] for k in ('command','angle','shear')]
    signals.append([t[list(data['units']).index('shear')][2] for t in obs])
    for i,(series,lo,hi,color) in enumerate(zip(signals,[-.03,-.03,-.01,-.45],
            [.23,.23,.14,.45],['#576883','#187a75','#ac5a1c','#7036a0'])):
        y=145+i*115
        def Y(value): return y+88*(hi-value)/(hi-lo)
        if j:
            svg.append(f'<rect x="{x+56}" y="{y}" width="126" height="88" fill="#e2ebe7"/>')
        svg.append(f'<path d="M{x} {Y(0)}h280" stroke="#a7b7bd"/>')
        points=' '.join(f'{x+3.5*(k+1)},{Y(v):.2f}' for k,v in enumerate(series))
        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.6"/>')
    for k in (0,16,52,80):
        label(x+k*3.5-6,602,f'{k*.02:g}',13)
label(34,602,'Time (s)',14)
label(34,647,'Shading marks the obstacle interval. The command stays fixed as the stop withdraws at 1.04 s.',17)
svg.append('</g></svg>')
body='\n'.join(svg)
ElementTree.fromstring(body)
(root / 'tentacle_change.svg').write_text(body, encoding='utf-8')

