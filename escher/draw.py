"""Fixed pen mechanics. Only motor numbers control the two traces."""
from html import escape

INK, ASH = "#3a2210", "#3f6a8a"


def card(name, actions):
    if len(actions) != 32 or any(type(a) is not int or not 0 <= a < 16 for a in actions):
        raise ValueError("Expected 32 paired motor commands")
    title = escape(name.removesuffix("_s1").replace("_", " "))
    parts = [f'<title>{title} — first output over 32 ticks, four local levels</title>',
             '<rect width="240" height="120" rx="8" fill="#f3e3c2"/>']
    for i in range(12):
        y = 10*i+7
        parts.append(f'<path d="M1 {y} q80 -6 238 -4" stroke="#965023" opacity=".07" fill="none"/>')
    parts.append(f'<text x="12" y="19" font-size="15" font-weight="bold">{title}</text>')
    for i in range(4):
        y = 84-17*i
        parts.append(f'<path d="M12 {y} q110 .7 216 0" stroke="#b8996a" stroke-width=".6"/>')
    for i,a in enumerate(actions):
        x,y = divmod(a,4)
        if x != y:
            parts.append(f'<path d="M{12+7*i} {84-17*x} v{17*(x-y)}" stroke="#b4461a" opacity=".48" stroke-dasharray="1 3"/>')
    for j,(color,label,left) in enumerate([(INK,"pulse",13),(ASH,"pulse removed",91)]):
        points = [(12+7*i,84-17*divmod(a,4)[j]) for i,a in enumerate(actions)]
        line = " ".join(f"{x},{y}" for x,y in points)
        style = 'stroke-dasharray="3 4" stroke-width="1.8"' if j else 'stroke-width="3.3"'
        parts.append(f'<g fill="none" stroke="{color}" {style}>')
        if j:
            parts.append(f'<polyline points="{line}" stroke="#f3e3c2" stroke-width="3"/>')
        parts.append(f'<polyline points="{line}"/><path d="M{left} 106 h18"/></g>')
        parts.append(f'<text x="{left+24}" y="110" font-size="12" fill="{color}">{label}</text>')
        for i,(x,y) in enumerate(points):
            if i in (0,31) or points[i-1][1] != y:
                parts.append(f'<circle cx="{x}" cy="{y}" r="{1.6 if j else 2.8}" fill="{color}"/>')
    return "\n".join(parts)


def svg(w,h,body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="pyro" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="Georgia,serif" fill="{INK}" '
            f'stroke-linecap="round" stroke-linejoin="round">\n{body}\n</svg>\n')


def render(records,out):
    sheet = ['<rect width="100%" height="100%" fill="#34251c"/>',
             '<text x="16" y="33" font-size="23" fill="#f3e3c2">Escher   /   Remove the first pulse</text>',
             '<text x="1000" y="32" text-anchor="end" font-size="15" fill="#f3e3c2">First output · 32 ticks → · four levels per card</text>']
    for i,r in enumerate(records):
        body = card(r["id"],r["actions"])
        (out/(r["id"]+".svg")).write_text(svg(240,120,body),encoding="utf8",newline="\n")
        sheet.append(f'<g transform="translate({16+248*(i%4)} {50+128*(i//4)})">{body}</g>')
    (out/"panel.svg").write_text(svg(1016,698,"\n".join(sheet)),encoding="utf8",newline="\n")
