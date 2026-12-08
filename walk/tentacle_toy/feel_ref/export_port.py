"""Export the ported tentacle parts (walk/tentport.py, PR 19) for the browser, and a Python reference for the JS parity check.
  python feel_ref/export_port.py [OUT_DIR]
Writes OUT_DIR/port_weights.json (sender head of touch school seed 3 on 16 segments, port bend cell seed 1 of the tracking arm)
and OUT_DIR/port_ref16.json (6 test touches: skin, port, the arm's joints and the object every tick, held; plus held over 300 touches
for the late port, which must match tport_late.json n16 b1 school 3). Then add the weights to web/feel.json with --merge."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); WALK = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, WALK)
os.environ.setdefault('TAG', '_trk')
import numpy as np, torch
import tentport as T, tentcomb as C, tentfeel as F, tenttouch as tc
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/portref'
os.makedirs(OUT, exist_ok=True)
GSEED, BSEED, ON = 3, 1, int(round(0.4 / F.DTT))


def flat(sd): return {k.replace('.', '_'): [float('%.7g' % x) for x in v.detach().numpy().ravel()] for k, v in sd.items()}


hd = T.Head(); hd.load_state_dict(torch.load(f'{WALK}/runs/tport_head_n16_{GSEED}.pt')); net = T.Net(); net.load_state_dict(torch.load(f'{WALK}/runs/tport_bend_{BSEED}_trk.pt'))
W = dict(head=flat(hd.state_dict()), bend=flat(net.state_dict()), note=f'port: sender head tport_head_n16_{GSEED} on touch school ttouch2_n16_shared_{GSEED}; '
         f'receiver tport_bend_{BSEED}_trk (408 numbers); the port switches on {ON} ticks (0.4 s) into the grab')
json.dump(W, open(f'{OUT}/port_weights.json', 'w'), separators=(',', ':'))

if '--merge' in sys.argv:
    for f in (f'{WALK}/tentacle_toy/web/feel.json', f'{WALK}/../docs/tentacle/feel.json'):
        d = json.load(open(f)); d['port'] = W; json.dump(d, open(f, 'w'), separators=(',', ':')); print('merged into', f)

n = 16; C.set_n(n); ps = C.touches(n, 300, 77_700 + n)
rng = np.random.default_rng(GSEED + 900); S = []
for p in ps:
    sk, _ = tc.episode(n, tc.SHAPES[p['shape']], p['size'], p['rot'], p['seg'], p['along'], p['side'], rng.uniform(0.004, 0.025), rng=rng); S.append(sk.astype(np.float32))
school = T.school(n, GSEED)
with torch.no_grad(): Q = np.concatenate([hd(T.cell_states(school, torch.from_numpy(np.stack(S[i:i + 100])))).numpy() for i in range(0, len(S), 100)])
cases, held = [], []
for i, p in enumerate(ps):
    r = F.episode(p, T.PortCell(net, T.Schedule(n, Q[i], on=ON)), record=i < 6); held.append(bool(r['held']))
    if i < 6:
        cases.append(dict(p=dict(shape=int(p['shape']), size=float(p['size']), rot=float(p['rot']), seg=int(p['seg']), along=float(p['along']), side=int(p['side'])),
                          skin=S[i].round(6).tolist(), port=Q[i].tolist(), P=[t[0].round(6).tolist() for t in r['trace']], obj=[t[1].round(6).tolist() for t in r['trace']],
                          held=bool(r['held']), drop_end=r['drop_end']))
json.dump(dict(on=ON, cases=cases, held=held), open(f'{OUT}/port_ref16.json', 'w'))
print('held (late port, 300 touches): %.3f' % np.mean(held))
