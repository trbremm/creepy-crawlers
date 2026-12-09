"""Effort into fatigue on the hilly meadow (log 2026-12-09 effort into fatigue). One run = one arm on fresh worlds:
  HILLS=1 EFFORT=none|hand|part FEED=speed|drive ARM=hand M=1 SEED=1 W0=9000 WORLDS=256 python decide/effort_meadow.py
Board: the decision board (choose.Brain, arm hand or a gate arm) with counted drives (DRIVES=chain, twoway_s<seed>); the effort cell and the
board's parts at density M. Prints one JSON row: points, eaten, deaths, exhausted seconds, the counted fatigue against the body's (RMSE,
bias), and mean ground speed on uphill / flat / downhill stretches."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('DRIVES', 'chain'); os.environ.setdefault('EM', os.environ.get('M', '1')); os.environ.setdefault('ESEED', os.environ.get('SEED', '1'))
import meadow as WD, choose as CH
m, seed = float(os.environ.get('M', '1')), int(os.environ.get('SEED', '1'))
os.environ.setdefault('IPART', f'twoway_s{min(seed, 3)}')
W0, NW = int(os.environ.get('W0', '9000')), int(os.environ.get('WORLDS', '256'))
rows = dict(points=[], eaten=[], caught=[], starved=[], exhausted_s=[]); ef = []; vs = {'up': [], 'flat': [], 'down': []}; dsum = []
for i in range(W0, W0 + NW, 64):
    b = CH.Brain(os.environ.get('ARM', 'hand'), seed, m); wd = WD.Meadow(range(i, min(i + 64, W0 + NW))); b.reset(wd.W)
    for k in range(int(WD.SECS / WD.DT)):
        o = wd.obs(); a, s = b.step(o); al = o['alive']
        ef.append(np.where(al, b.dr[1] - o['fatigue'], np.nan)); wd.step(a, s)
        mv = al & (s > 0.5)
        for key, sel in (('up', wd.grade > 0.1), ('flat', np.abs(wd.grade) <= 0.1), ('down', wd.grade < -0.1)):
            vs[key] += list(wd.v[mv & sel]); 
        dsum += list(wd.D[al])
        if not wd.alive.any(): break
    sc = wd.score()
    for kk in rows: rows[kk] += list(sc[kk])
e = np.concatenate([x.ravel() for x in ef])
out = dict(hills=WD.HILLS, effort=WD.EFFORT, feed=os.environ.get('FEED', 'speed'), arm=os.environ.get('ARM', 'hand'), m=m, seed=seed, worlds=f'{W0}-{W0 + NW - 1}',
           **{k: round(float(np.mean(v)), 3) for k, v in rows.items()}, points_sem=round(float(np.std(rows['points']) / np.sqrt(NW)), 3),
           fatigue_rmse=round(float(np.sqrt(np.nanmean(e ** 2))), 4), fatigue_bias=round(float(np.nanmean(e)), 4),
           **{f'v_{k}': round(float(np.mean(v)), 3) if v else None for k, v in vs.items()}, D_mean=round(float(np.mean(dsum)), 3))
print(json.dumps(out), flush=True)
