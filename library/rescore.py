"""Re-score seek and antenna cells against the teacher ONE TICK LATE (LOG 2026-12-08): a field slice is heard one tick after it is written,
so a cell cannot answer before the tick after its input; the teacher itself one tick late scores RMSE 0.16 against the on-time teacher on
the seek test. Bar: RMSE <= 0.10 against the one-tick-late teacher. Updates library/parts/<name>.json (old scores kept)."""
import os, sys, json, glob, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import school as S, lib
os.environ['DARK'] = '0.5'; import seek as SK; SK.DARK = 0.5
for name in lib.shelf('cell', 'seek', ready=False) + lib.shelf('cell', 'antenna', ready=False):
    m = lib.meta(name); p = lib.load(name); lay, outs = m['port']['slots'], m['port']['out_slices']
    with torch.no_grad():
        if m['job'] == 'seek':
            x = SK.eyes_seq(256, 400, np.random.default_rng(999)); y = SK.teacher(x[..., 0], x[..., 1]); out = S.cell_run(p, lay, outs, x[:, :, None])[..., 0]
        else:
            s, f = S.antenna_seq(256, 400, np.random.default_rng(999)); y = S.antenna_teacher(s, f[..., 0], f[..., 1])
            out = S.cell_run(p, lay, outs, torch.stack([torch.stack([s, torch.zeros_like(s)], -1), f], 2))[..., 0]
    r = {l: float(torch.sqrt(((out[:, 10:] - y[:, 10 - l:400 - l]) ** 2).mean())) for l in (0, 1, 2)}
    best = min(r, key=r.get)
    m['scores'].update(rmse_late1=r[1], rmse_late2=r[2], rmse_ontime=r[0]); m['ready'] = r[1] <= 0.10
    m['bar'] = 'RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences'; json.dump(m, open(f'{lib.SHELF}/{name}.json', 'w'), indent=1)
    print(f"{name:18s} on time {r[0]:.3f}  late 1 {r[1]:.3f}  late 2 {r[2]:.3f}  -> ready {m['ready']}")
