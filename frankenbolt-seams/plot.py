"""Draw the four recorded path pairs at a common scale."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).parent
def read(name):return json.loads((p/name).read_bytes())
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="432" viewBox="0 0 1040 432" font-family="Segoe UI, sans-serif" fill="#39291d"><rect width="100%" height="100%" rx="18" fill="#f9f0dd"/>']
def label(x,y,s,size=18,align='start',color='#39291d',weight=500):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{weight}">{s}</text>')
label(30,43,'Where two histories took the same brain',30,weight=650)
label(30,76,'15 seconds of free rolling after 20 seconds of silence. Each pair starts at the same dot.',20)
for i,angle in enumerate([0,45,90,135]):
    rows=read(f'twin-{angle}.json')
    x=136+256*i
    y=229
    label(x,118,f'{angle}°  /  {angle+180}°',19,'middle')
    for radius in [35,70,105]:
        parts.append(f'<circle cx="{x}" cy="{y}" r="{radius}" stroke="#c6b89d" stroke-dasharray="3 4" fill="none"/>')
    for j,color in enumerate(['#a94720','#12695f']):
        pts=[(x,y)]+[(x+350*(r['positions'][j][0]-2),y-350*(r['positions'][j][1]-2)) for r in rows]
        line=' '.join(f'{u:.2f},{v:.2f}' for u,v in pts)
        parts.append(f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="4" stroke-linejoin="round"/>')
        parts.append(f'<circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="6" fill="{color}"/>')
    parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#39291d"/>')
    d=read('rolling.json')[i]['end_mm']/10
    label(x,363,f'{d:.1f} cm apart',20,'middle',weight=650)
label(30,407,'●  First exposure angle',18,color='#a94720')
label(285,407,'●  Opposite angle',18,color='#12695f')
label(1008,407,'Each circle adds 10 cm  ·  Planar twin',18,'end')
parts.append('</svg>')
svg=p/'paths.svg'
svg.write_text(''.join(parts),encoding='utf-8')
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport=dict(width=1040,height=432),device_scale_factor=1)
    page.goto(svg.resolve().as_uri())
    page.screenshot(path=str(p/'paths.png'))
    browser.close()

