"""Data plot of the four-hop returns and a single receptor intervention."""
from pathlib import Path
from .circulation_school import start, observe, scan


def plot():
    net = start(1)
    for _ in range(5):
        net.tick()
    cycles, _, _, _, _ = observe(net, detail=True)
    hit = scan(1)['hits'][0]
    assert hit['t'] == 5
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 640">',
             '<title>One returning pulse changes a firing decision</title>',
             '<rect width="1100" height="640" fill="#081727"/>',
             '<g font-family="Segoe UI, sans-serif" fill="#eaf4fb">']

    def label(x,y,size,value,color='#eaf4fb'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')

    def at(p):
        x,y,z = p
        return 277+45*x-43*y, 355+20*x+15*y-68*z

    label(45,48,16,'VOLUME   /   01      •      144 CELLS      •      TICKS 5–9','#7adbcf')
    label(45,98,36,'A pulse comes back to its source')
    gold = '#ffcb77'
    for p in net.phase:
        x,y = at(p)
        lines.append(f'<circle cx="{x}" cy="{y}" r="2" fill="#587189"/>')
    for cycle,mass,_ in sorted(cycles,key=lambda r:r[0][0]==hit['site']):
        focus = cycle[0] == hit['site']
        color = gold if focus else '#58e1d6'
        w = 5 if focus else 1 + 8*mass
        coords = ' '.join('%s,%s' % at(p) for p in cycle+(cycle[0],))
        opacity = 1 if focus else .55
        lines.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="{w}" '
                     f'opacity="{opacity}" stroke-linejoin="round" fill="none"/>')
        if focus:
            x,y = at(cycle[0])
            lines.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{gold}"/>')
            label(x+12,y-10,15,'(1, 0, 3)',gold)
    label(44,578,17,'Projected paths of four-step returns','#7adbcf')
    label(44,605,15,'Gold marks the loop tested on the right.','#b4c6de')
    label(600,180,22,'Uptake at the source on tick 9')
    label(600,215,16,'One neighbour is firing. Above the threshold,')
    label(600,239,16,'the cell needs a second neighbour to fire.')
    total = hit['total']
    for y,name,v,answer in [(310,'Whole dose',total,'quiet'),
                            (410,'Own return masked',total-hit['return_dose'],'fires')]:
        label(600,y,17,name)
        label(895,y,17,f'{v:.4f}   /   {answer}',gold)
        lines.append(f'<rect x="600" y="{y+14}" width="{v*5000}" height="15" fill="#58e1d6"/>')
    lines.append('<path d="M975 318V370 M975 418V454" stroke="#fff" stroke-dasharray="3 4"/>')
    label(850,477,15,'0.075 threshold','#b4c6de')
    label(600,547,20,f"Four ticks later, {hit['changed_routes']} cells distribute")
    label(600,574,20,'their flow differently.')
    return '\n'.join(lines+['</g></svg>',''])


if __name__ == '__main__':
    dest = Path(__file__).resolve().parents[1]/'log/2026-12-17/circulation.svg'
    dest.write_text(plot(),encoding='utf8')
