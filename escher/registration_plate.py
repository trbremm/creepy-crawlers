"""Render measured slices as a static, offline evidence plate."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from mendel.registration import KINDS


def plate(folder,seed):
    titles = ['Columns','Grid','Rewired','Crossbar','Half-turn']
    subtitles = ['No sideways links','Local neighbours','Shuffled neighbours','Whole rows and columns','Grid with a twisted join']
    rows = []
    for key in KINDS:
        d = json.loads((folder/f'{seed}-{key}.json').read_bytes())
        a,b = d['learned']['probes'][4:6]
        diff = [u-v for u,v in zip(a['volume'],b['volume'])]
        rows.append([diff[50:75],diff[100:125],d['delta'][:25],d['drive'][:25]])
    limits = [max(abs(x) for r in rows for x in r[j]) for j in range(4)]
    svg = []
    def label(x,y,s,size=21,color='#482b1b',font='Segoe UI',anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" fill="{color}">{s}</text>')
    def line(y):
        svg.append(f'<path d="M38 {y}H1050" stroke="#cfb997" stroke-width="1.5"/>')
    label(38,48,f'PANDORA    /    DREAMSCAPE                                  DIRECTION STUDY     ·     SEED {seed}',19,'#89512b')
    label(38,113,'Where does “A feeds B” register?',53,font='Georgia')
    label(38,161,'The same two endpoints enter every brain. Only the sensory wiring changes.',24)
    line(190)
    label(38,233,'Wiring',26,font='Georgia')
    for j,title in enumerate(['Pulse · z2','Pulse · z4','Memory','Contribution']):
        center = 385+188*j
        label(center,233,title,25,font='Georgia',anchor='middle')
        label(center,263,f'± {limits[j]:.3f}',19,'#875939',anchor='middle')
    for i,row in enumerate(rows):
        y = 287+i*176
        label(38,y+65,titles[i],31,font='Georgia')
        label(38,y+100,subtitles[i],19)
        for j,values in enumerate(row):
            for k,v in enumerate(values):
                x = 385+188*j+(k%5-2)*30
                h = y+15+(k//5)*30
                svg.append(f'<rect x="{x-14}" y="{h-14}" width="28" height="28" rx="4" fill="#eadcc1"/>')
                color = '#146969' if v>0 else '#ae4722'
                radius = 13*(abs(v)/limits[j])**.34
                if radius>.45:
                    svg.append(f'<circle cx="{x}" cy="{h}" r="{radius}" fill="{color}"/>')
        line(y+163)
    label(38,1200,'●  Positive',23,'#146969')
    label(198,1200,'●  Negative',23,'#ae4722')
    label(380,1200,'Dot size uses a power scale shared down each column.',22)
    label(38,1253,'Pulse',24,font='Georgia')
    label(229,1253,'A minus B after six ticks, at depths 2 and 4 of seven layers.',22)
    label(38,1293,'Memory',24,font='Georgia')
    label(229,1293,'Change in outgoing preference versus the opposite lesson.',22)
    label(38,1333,'Contribution',24,font='Georgia')
    label(229,1333,'How that change affects the A minus B input to the motors.',22)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page(offline=True,viewport=dict(width=1088,height=1376))
        page.set_content('<body style="margin:0;background:#fbf1db"><svg width="1088" height="1376">'+''.join(svg)+'</svg>')
        page.screenshot(path=folder/f'plate-{seed}.png')
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,required=True)
    parser.add_argument('--seed',type=int,default=11,choices=[11,29,47])
    args = parser.parse_args()
    plate(args.folder,args.seed)
