"""How closely do the chain drives (decide/integrator.py) follow the body's hunger and fatigue on a live meadow? (log 2026-12-09 13:54)
  IPART=twoway_s1 MS=1,2,3,0.5 WORLDS=32 python decide/drive_check.py -> decide/results/drive_check<TAG>.json
Hand-rule board driven by the CHAIN drives; reports RMSE and worst error of the chain levels vs 1 - energy and the body's fatigue."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['DRIVES'] = 'chain'
import choose as CH, meadow as WD
out = []
for m in [float(x) for x in os.environ.get('MS', '1,2,3,0.5').split(',')]:
    for seed in [int(x) for x in os.environ.get('SEEDS', '1').split(',')]:
        b = CH.Brain(os.environ.get('ARM', 'hand'), seed, m); wd = WD.Meadow(range(7000, 7000 + int(os.environ.get('WORLDS', '32')))); b.reset(wd.W); eh, ef = [], []
        for k in range(int(WD.SECS / WD.DT)):
            o = wd.obs(); a, s = b.step(o); al = o['alive']
            eh.append(np.where(al, b.dr[0] - o['hunger'], np.nan)); ef.append(np.where(al, b.dr[1] - o['fatigue'], np.nan)); wd.step(a, s)
        eh, ef = np.array(eh), np.array(ef)
        r = dict(part=os.environ.get('IPART', 'twoway_s1'), m=m, seed=seed, hunger_rmse=float(np.sqrt(np.nanmean(eh ** 2))), hunger_worst=float(np.nanmax(np.abs(eh))),
                 hunger_bias=float(np.nanmean(eh)), fatigue_rmse=float(np.sqrt(np.nanmean(ef ** 2))), fatigue_worst=float(np.nanmax(np.abs(ef))), fatigue_bias=float(np.nanmean(ef)),
                 points=float(wd.score()['points'].mean()))
        out.append(r); print(json.dumps(r), flush=True)
json.dump(out, open(os.path.join(HERE, 'results', f'drive_check{os.environ.get("TAG", "")}.json'), 'w'), indent=1)
