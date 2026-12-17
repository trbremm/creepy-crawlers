"""One polyline per live pen performance. No curve or shape generators."""
from html import escape

COLORS=dict(burn="#412516",honey="#d59d60",paper="#ffedc8",rust="#b85b37",
            sage="#91a994",ash="#7f9da3",air="none")


def line(command,points):
    a,b,c,d,e,f=command["matrix"]
    coords=" ".join(f"{a*x+c*y+e:.3f},{b*x+d*y+f:.3f}" for x,y in points)
    return (f'<polyline points="{coords}" fill="{COLORS[command["fill"]]}" '
            f'stroke-width="{command["width"]}"/>')

def sheet(panels,w,h):
    body=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*2}" height="{h*2}" '
          f'viewBox="0 0 {w} {h}" stroke="#412516" stroke-linecap="round" stroke-linejoin="round">',
          '<rect width="100%" height="100%" fill="#342319" stroke="none"/>']
    for x,y,width,height,label,content in panels:
        body.append(f'<g transform="translate({x} {y})"><title>{escape(label)}</title>'
                    f'<rect width="{width}" height="{height}" rx="7" stroke="none" fill="#f3e1bd"/>'
                    f'{content}</g>')
    return "\n".join(body+["</svg>",""])
