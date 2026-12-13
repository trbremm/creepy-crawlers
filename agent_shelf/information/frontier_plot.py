"""Generate the three input cubes in PRIMITIVES.md."""
from itertools import combinations
from pathlib import Path


def draw():
    ink,amber,teal,cream = "#432f25","#ba4e21","#14736f","#fff7e6"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="492" viewBox="0 0 1140 492">',
           '<title>Counting changed edges misses the distinction between more logic and more memory</title>',
           f'<rect width="1140" height="492" fill="{cream}"/>']
    def label(x,y,s,size=18,color=ink,weight=400):
        out.append(f'<text x="{x}" y="{y}" text-anchor="middle" fill="{color}" font-family="Segoe UI, sans-serif" font-weight="{weight}" font-size="{size}">{s}</text>')
    def line(p,q,c,w,dash="none"):
        out.append(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
    label(570,42,"Where does a single input flip change the answer?",29,ink,650)
    label(570,74,"Filled points mean yes. Orange edges cross from yes to no.",18)
    for i,(name,yes,caption,detail) in enumerate([
        ("Face diagonal",{0,6},"One equality test","Compare the first two bits, then gate."),
        ("Opposite corners",{0,7},"More memory","Three histories must stay distinct."),
        ("Parity",{1,2,4,7},"Two XOR updates","Each colour forms a tetrahedron.")]):
        cx = 190+380*i
        if i:
            line((cx-190,104),(cx-190,467),"#d8c9af",1)
        label(cx,130,name,23,ink,650)
        # Coordinate order is horizontal, vertical, depth.
        pts = [(cx-105+143*(x>>2)+67*(x&1),348-134*((x>>1)&1)-51*(x&1)) for x in range(8)]
        if i==0:
            corners = " ".join("%s,%s"%pts[x] for x in (0,4,6,2))
            out.append(f'<polygon points="{corners}" fill="{teal}" opacity=".10"/>')
        if i==2:
            for x,y in combinations(range(8),2):
                if (x in yes)==(y in yes):
                    line(pts[x],pts[y],teal if x in yes else ink,1.8,"5 4")
        count = 0
        for x,y in combinations(range(8),2):
            if (x^y).bit_count()!=1:
                continue
            changed = (x in yes)!=(y in yes)
            count += changed
            line(pts[x],pts[y],amber if changed else "#b2a08a",4 if changed else 2)
        for x,(a,b) in enumerate(pts):
            out.append(f'<circle cx="{a}" cy="{b}" r="8" fill="{teal if x in yes else cream}" stroke="{ink}" stroke-width="2"/>')
            if i<2 and x in yes:
                label(a+(-30 if x==0 else 31),b+5,format(x,"03b"),16,teal,650)
        label(cx,389,f"{count} changed edges",18,amber,650)
        label(cx,424,caption,22,ink,650)
        label(cx,454,detail,16)
    return "\n".join(out+["</svg>"])+"\n"


if __name__=="__main__":
    Path(__file__).with_name("frontier.svg").write_text(draw(),encoding="utf-8")
