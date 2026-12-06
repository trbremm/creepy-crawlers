"""Render recorded tentacle rollouts as small GIFs in the owner's pyrography style (wood, burnt outlines, stipple, hatching for muscle effort).
python3 render.py out.gif title rec1.json [label1] [rec2.json label2 ...]  -> panels side by side"""
import json, math, random, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 300, 260
X0, Z1, SC = -1.75, 2.35, W / 3.5
BURN = (58, 34, 16)

def px(x): return (x - X0) * SC
def pz(z): return (Z1 - z) * SC

def wood():
    rnd = random.Random(3)
    im = Image.new('RGB', (W, H), (234, 214, 171)); dr = ImageDraw.Draw(im)
    for i in range(40):
        y0 = rnd.random() * H; c = 150 + rnd.randint(-15, 15)
        pts = [(x, y0 + math.sin(x * 0.02 + i) * 3) for x in range(0, W + 10, 10)]
        dr.line(pts, fill=(c + 40, c + 10, c - 40), width=1)
    for x in range(0, W, 5): dr.line([(x, pz(2.26) - 1), (x + 6, pz(2.26) - 10)], fill=(120, 90, 60), width=1)
    dr.line([(0, pz(2.26)), (W, pz(2.26))], fill=BURN, width=2)
    dr.line([(0, pz(0.4)), (W, pz(0.4))], fill=BURN, width=2)
    for i in range(160): dr.point((rnd.random() * W, pz(0.4) + 2 + rnd.random() ** 1.5 * (H - pz(0.4))), fill=BURN)
    return im

def font(sz):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        try: return ImageFont.truetype(f, sz)
        except Exception: pass
    return ImageFont.load_default()

F = font(13)

def panel(bg, fr, label, tick):
    im = bg.copy(); dr = ImageDraw.Draw(im); rnd = random.Random(7)
    P = [(px(p[0]), pz(p[1])) for p in fr['P']]; n = len(P) - 1
    rad = [max(2.0, (0.05 - 0.028 * i / n) * SC) for i in range(n + 1)]
    nr = []
    for i in range(n + 1):
        a, b = P[max(0, i - 1)], P[min(n, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; nr.append((-dy / l, dx / l))
    Lf = [(P[i][0] + nr[i][0] * rad[i], P[i][1] + nr[i][1] * rad[i]) for i in range(n + 1)]
    Rt = [(P[i][0] - nr[i][0] * rad[i], P[i][1] - nr[i][1] * rad[i]) for i in range(n + 1)]
    dr.polygon(Lf + Rt[::-1], fill=(232, 206, 170))
    for k in range(n):   # stipple + hatching for muscle effort (aR on one side, aL on the other)
        a, b = P[k], P[k + 1]; n0 = nr[k]
        for j in range(14):
            u, v = rnd.random(), rnd.random() ** 0.6
            if rnd.random() > v: continue
            x, y = a[0] + (b[0] - a[0]) * u - n0[0] * rad[k] * v, a[1] + (b[1] - a[1]) * u - n0[1] * rad[k] * v
            dr.point((x, y), fill=BURN)
        for side, val in ((1, fr['a'][k][0]), (-1, fr['a'][k][1])):
            for j in range(round(val * 4)):
                u = (j + 0.5) / max(1, round(val * 4)); ex, ey = a[0] + (b[0] - a[0]) * u + n0[0] * rad[k] * side, a[1] + (b[1] - a[1]) * u + n0[1] * rad[k] * side
                dr.line([(ex, ey), (ex - n0[0] * rad[k] * side * 0.6, ey - n0[1] * rad[k] * side * 0.6)], fill=(70, 40, 20), width=1)
    dr.line(Lf, fill=BURN, width=2); dr.line(Rt, fill=BURN, width=2)
    for i in range(1, n): dr.line([Lf[i], Rt[i]], fill=(110, 70, 40), width=1)
    dr.ellipse([P[0][0] - 4, P[0][1] - 4, P[0][0] + 4, P[0][1] + 4], fill=BURN)
    t = fr['tgt']; tx, ty = px(t[0]), pz(t[1])
    dr.line([(tx - 5, ty - 5), (tx + 5, ty + 5)], fill=(140, 40, 15), width=2); dr.line([(tx + 5, ty - 5), (tx - 5, ty + 5)], fill=(140, 40, 15), width=2)
    tip = P[n]; dr.ellipse([tip[0] - 2, tip[1] - 2, tip[0] + 2, tip[1] + 2], outline=BURN)
    dr.text((6, H - 18), label, fill=BURN, font=F); dr.text((W - 56, H - 18), f'{tick * 0.02:4.1f} s', fill=BURN, font=F)
    return im

def main():
    out, title = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    recs = [(json.load(open(args[i])), args[i + 1]) for i in range(0, len(args), 2)]
    bg = wood(); T = min(len(r['frames']) for r, _ in recs); frames = []
    tf = font(14)
    for t in range(0, T, 3):
        canvas = Image.new('RGB', (W * len(recs), H + 22), (243, 239, 230)); d2 = ImageDraw.Draw(canvas)
        d2.text((6, 3), title, fill=BURN, font=tf)
        for j, (r, lab) in enumerate(recs): canvas.paste(panel(bg, r['frames'][t], lab, t), (W * j, 22))
        frames.append(canvas.quantize(colors=64, method=Image.Quantize.MEDIANCUT))
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=60, loop=0, optimize=True)
    print(out, len(frames), 'frames')

main()
