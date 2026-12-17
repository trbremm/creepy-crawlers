"""Pen mechanics and independent raster measurements. No image enters the renderer."""
import math
import random

WIDTH, HEIGHT = 240, 120
RADIUS = .74
VECTORS = [(0,0),(1.45,0),(1.025,1.025),(0,1.45),(-1.025,1.025)]


def pen(action):
    return 0 if not action else 1+(action-1)%4


def positions():
    for y in range(1,HEIGHT,2):
        for x in range(1,WIDTH,2):
            yield x,y


def marks(actions):
    for (x,y),a in zip(positions(),actions,strict=True):
        if type(a) is not int or not 0<=a<len(VECTORS):
            raise ValueError("Invalid motor")
        if a:
            dx,dy=VECTORS[a]
            yield x,y,dx,dy


def paths(actions):
    return "".join(f"M{x+.5-dx:g} {y+.5-dy:g}l{2*dx:g} {2*dy:g}" for x,y,dx,dy in marks(actions))


def plate(actions):
    return ('<rect width="240" height="120" rx="6" fill="#f3e1bd"/>'
            f'<path d="{paths(actions)}" fill="none" stroke="#482713" '
            f'stroke-width="{2*RADIUS}" stroke-linecap="round"/>')


def svg(w,h,inside):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="pyro" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{inside}</svg>\n')


def print_set(out,names,drawings):
    sheet=['<rect width="100%" height="100%" fill="#372218"/>']
    for i,(name,actions) in enumerate(zip(names,drawings,strict=True)):
        card=plate(actions)
        (out/(name+".svg")).write_text(svg(240,120,card),encoding="utf8",newline="\n")
        sheet.append(f'<g transform="translate({10+i//3*490} {10+i%3*250}) scale(2)">{card}</g>')
    (out/"panel.svg").write_text(svg(990,760,"".join(sheet)),encoding="utf8",newline="\n")


def mask(actions):
    # Test pixel centres against each round-capped segment.
    pixels=set()
    for x,y,dx,dy in marks(actions):
        for j in range(-2,3):
            for i in range(-2,3):
                t=max(-1,min(1,(i*dx+j*dy)/(dx*dx+dy*dy)))
                if (i-t*dx)**2+(j-t*dy)**2 <= RADIUS**2 and 0<=x+i<WIDTH and 0<=y+j<HEIGHT:
                    pixels.add((y+j)*WIDTH+x+i)
    return pixels


def reference(frame):
    # Same stride and nib. Choose the darkest diameter by hand.
    def sample(x,y):
        return frame[y*WIDTH+x] if 0<=x<WIDTH and 0<=y<HEIGHT else 255
    axes=[(1,0),(1,1),(0,1),(-1,1)]
    for x,y in positions():
        cost=[sample(x-i,y-j)+sample(x+i,y+j) for i,j in axes]
        yield 1+cost.index(min(cost)) if sample(x,y)<180 else 0


def silhouette(frame):
    return [0 if v<245 else 255 for v in frame]


def boundary(frame):
    # Scoring only. Neither boundary nor reference is sent to the pupil.
    return {i for i,v in enumerate(frame) if 0<i%WIDTH<WIDTH-1 and WIDTH<=i<WIDTH*(HEIGHT-1)
            and any(frame[i+j]!=v for j in (-1,1,-WIDTH,WIDTH))}


def dice(ink,pixels):
    return round(2*len(pixels & ink)/max(1,len(pixels)+len(ink)),5)


def measure(frame,actions,frozen):
    ink={i for i,v in enumerate(frame) if v<180}
    def score(pixels):
        return dice(ink,pixels)
    shuffled=actions.copy()
    random.Random(71).shuffle(shuffled)
    rotated=[0 if a==0 else 1+(a+1)%4 for a in actions]
    dots={y*WIDTH+x for x,y in positions() if y*WIDTH+x in ink}
    return dict(strokes=sum(bool(a) for a in actions),learned=score(mask(actions)),
                frozen=score(mask(frozen)),turned=score(mask(rotated)),
                shuffled=score(mask(shuffled)),dots=score(dots),rule=score(mask(list(reference(frame)))))
