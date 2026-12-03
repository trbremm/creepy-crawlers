"""GIF of one arena generation.  python arena_anim.py runs/arena/<name>_g<gen>.npz [secs 60] [seed] [out.gif] [label]
Replays the population stored in the checkpoint (the top 3 parents are its first 3 rows) in a fresh arena and draws it:
grey = boulders and walls, black = pits, green = food, dark red = corpses; spiders are drawn with their 8 legs (feet that
grip are dots), coloured by energy (blue = low, orange = high); the 3 parents carry a white ring; a red ring = biting."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import arena

PX = 9.0; SZ = int(2 * arena.HALF * PX) + 20


def w2p(p): return (p[..., 0] + arena.HALF) * PX + 10, (arena.HALF - p[..., 1]) * PX + 10


def col(e):
    f = float(np.clip(e / arena.EMAX, 0, 1)); return (int(60 + 195 * f), int(110 + 60 * f), int(230 - 200 * f))


def main():
    path = sys.argv[1]; secs = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 777
    out = sys.argv[4] if len(sys.argv) > 4 else path.replace('.npz', '.gif').replace('/runs/', '/results/'); label = sys.argv[5] if len(sys.argv) > 5 else os.path.basename(path)
    P = np.load(path)['pop']; body = 'dot' if '_dot_' in path else 'legs'
    scen = os.path.basename(path).split('_')[1] if os.path.basename(path).startswith('isl_') else 'open'
    st = arena.generation(P, seed, secs, body, '_p0_' not in path, record=True, rec_every=10, scen=scen)
    hip = st['body']['hip']; bl = st['body']['blen']; sz = st['body']['size']; frames = []; kills = 0; ev = st['events']; ei = 0
    for fr in st['rec']:
        im = Image.new('RGB', (SZ, SZ + 24), (225, 215, 190)); d = ImageDraw.Draw(im)
        if fr.get('fronts') is not None:
            fl, frr = fr['fronts']; Rw = st['R']; H = arena.HALF + 2
            for x0, x1 in ((-H, fl), (frr, H)):
                if x1 > x0:
                    poly = np.array([[x0, -H], [x1, -H], [x1, H], [x0, H]]) @ Rw.T; d.polygon([tuple(map(float, w2p(q))) for q in poly], fill=(200, 60, 40))
        for x, y, r in st['pits']:
            cx, cy = w2p(np.array([x, y])); d.ellipse([cx - r * PX, cy - r * PX, cx + r * PX, cy + r * PX], fill=(25, 20, 15))
        for x, y, r in st['bo']:
            cx, cy = w2p(np.array([x, y])); d.ellipse([cx - r * PX, cy - r * PX, cx + r * PX, cy + r * PX], fill=(130, 125, 120))
        for p in fr['food']:
            cx, cy = w2p(p); d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(40, 150, 40))
        for p in fr['corpses']:
            cx, cy = w2p(p); d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(120, 30, 30))
        for s in np.nonzero(fr['alive'])[0]:
            c, sn = np.cos(fr['th'][s]), np.sin(fr['th'][s]); R = np.array([[c, -sn], [sn, c]]); p0 = fr['pos'][s]; cl = col(fr['E'][s] / sz[s] ** 2)
            if fr['feet'] is not None:
                for i in range(arena.NLEG):
                    h = w2p(p0 + R @ hip[s, i]); f = w2p(p0 + R @ fr['feet'][s, i]); d.line([h, f], fill=(40, 30, 20), width=2)
                    if fr['grip'][s, i] > 0.5: d.ellipse([f[0] - 1.5, f[1] - 1.5, f[0] + 1.5, f[1] + 1.5], fill=(40, 30, 20))
            a = w2p(p0 + R @ np.array([bl[s] / 2 + 0.1, 0])); b = w2p(p0 + R @ np.array([-bl[s] / 2 - 0.1, 0])); d.line([a, b], fill=cl, width=int(round(7 * sz[s])))
            hx, hy = w2p(p0 + R @ np.array([bl[s] / 2 + 0.1, 0])); d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=(20, 20, 20))
            cx, cy = w2p(p0)
            if s < 3: d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=(255, 255, 255), width=1)
            if fr['bite'][s]: d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], outline=(220, 0, 0), width=2)
        while ei < len(ev) and ev[ei][0] * arena.DT <= fr['t']:
            kills += ev[ei][1] == 'kill'; ei += 1
        d.text((10, SZ + 4), f"{label}   t {fr['t']:4.1f} s   alive {int(fr['alive'].sum())}/{len(fr['alive'])}   kills so far {kills}", fill=(0, 0, 0))
        frames.append(im)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=100, loop=0, optimize=True)
    print(out, len(frames), 'frames; deaths:', {c: int((st['cause'] == c).sum()) for c in ('starved', 'eaten', 'pit', 'wall', '')}, 'kills', int(st['kills'].sum()), 'food', int(st['eaten'].sum()))


if __name__ == '__main__':
    main()
