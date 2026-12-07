"""Export for the browser toy: the arm's XML without an object (lesson 5-7 world), the cells' numbers, and reference episodes for a parity check.
   python export_js.py <out.json> <ref.json>"""
import os, sys, json
os.environ['STEP'] = '7'
import numpy as np, tentcontact as C, tentacle as tt
out, refp = sys.argv[1], sys.argv[2]
def base_xml(n):
    p = dict(shape=0, size=0.05, rot=0.0, side=1, d0=0.3, v=0.4, u=0.5, vz=0.0); W = C.World.__new__(C.World)
    import re
    x = tt.xml(n, muscles=True, floor=False, ceiling=False).replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>')
    x = re.sub(r'<body name="(s\d+)" pos', r'<body name="\1" gravcomp="1" pos', x)
    x = x.replace('contype="1" conaffinity="2"', 'contype="1" conaffinity="3"'); far = int(np.ceil(0.2 / (tt.LENGTH / n) - 1e-9))
    x = x.replace('<actuator>', '<contact>' + ''.join(f'<exclude body1="s{i}" body2="s{j}"/>' for i in range(n) for j in range(i + 2, min(n, i + far + 1))) + '</contact><actuator>')
    return x
cells = {}
for name, tag, seed, key in [('push', 'hard', 2, 'theta'), ('wrap', 'hard_s5n', 1, 'theta'), ('grab', 'hard_s6', 2, 'theta'), ('deliver', 'hard_s7', 1, 'theta')]:
    f = os.environ.get('DELIVER_NPZ') if name == 'deliver' and os.environ.get('DELIVER_NPZ') else f'{C.HERE}/runs/tcontact_{tag}_{seed}.npz'
    if os.path.exists(f): th = np.load(f)[key]; cells[name] = dict(theta=[float(v) for v in th], nin=int((len(th) - C.HID - C.HID * C.NOUT - C.NOUT) // C.HID), tag=tag, seed=seed)
json.dump(dict(xml={str(n): base_xml(n) for n in (16, 24)}, cells=cells, const=dict(LENGTH=tt.LENGTH, BASEZ=tt.BASEZ, JMAX=tt.JMAX, R0=tt.R0, R1=tt.R1, HID=C.HID, NOUT=C.NOUT, DTT=C.DTT, SUB=C.SUB)), open(out, 'w'))
print({k: (v['nin'], len(v['theta'])) for k, v in cells.items()}, os.path.getsize(out))
