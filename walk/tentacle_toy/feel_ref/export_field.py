"""Export the field-port tentacle parts (walk/tentfield.py + tentfield_es.py, PR 34) for the browser, and a Python reference for the JS check.
  python feel_ref/export_field.py [OUT_DIR] [--merge]
Sender: ring head tfield_head_n16_3 on touch school ttouch2_n16_shared_3 (the page's touch school). Each segment's touch cell drives a ring
of 16 points (activities and learned angles); the ring's field m = (2/16) sum a (cos th, sin th). Port slice (hand-written): the field is
written back as a clean ring at even angles, p_k = m_x cos th_k + m_y sin th_k. Receiver: field bend cell tfield_bend_1_es_2_best (ES
fine-tuned, 30 inputs: own 6, neighbours 3 + 3, its own port ring 16, segment length, 1).
Writes OUT_DIR/field_weights.json and OUT_DIR/field_ref16.json (6 test touches traced with the port on at once; held over 300 touches at
once and 0.4 s late, which must match tfield_boards_es_2_best.json n16_b1 es_school_3 / _late). --merge adds the weights to the page's
feel.json under 'field'."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); WALK = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, WALK)
os.environ.setdefault('TAG', '_trk'); os.environ.setdefault('NSEG', '16')
import numpy as np, torch
import tentport as T, tentfield as TF, tentcomb as C, tentfeel as F, tenttouch as tc
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/fieldref'
os.makedirs(OUT, exist_ok=True)
GSEED, BSEED, BTAG, ON = 3, 1, '_es_2_best', int(round(0.4 / F.DTT))
NTEST = int(os.environ.get('NTEST', '300'))


def flat(sd): return {k.replace('.', '_'): [float('%.7g' % x) for x in v.detach().numpy().ravel()] for k, v in sd.items()}


hd = TF.RingHead(); hd.load_state_dict(torch.load(f'{WALK}/runs/tfield_head_n16_{GSEED}.pt')); net = TF.Net(); net.load_state_dict(torch.load(f'{WALK}/runs/tfield_bend_{BSEED}{BTAG}.pt'))
W = dict(head=flat(hd.state_dict()), bend=flat(net.state_dict()), K=TF.K,
         note=f'field port: sender ring head tfield_head_n16_{GSEED} on touch school ttouch2_n16_shared_{GSEED}; port slice hand-written (clean ring of 16 at even angles); '
              f'receiver tfield_bend_{BSEED}{BTAG} ({sum(q.numel() for q in net.parameters())} numbers, ES fine-tuned)')
json.dump(W, open(f'{OUT}/field_weights.json', 'w'), separators=(',', ':'))
if '--merge' in sys.argv:
    for f in (f'{WALK}/tentacle_toy/web/feel.json', f'{WALK}/../docs/tentacle/feel.json'):
        d = json.load(open(f)); d['field'] = W; json.dump(d, open(f, 'w'), separators=(',', ':')); print('merged into', f)

n = 16; C.set_n(n); ps = C.touches(n, NTEST, 77_700 + n)
rng = np.random.default_rng(GSEED + 900); S = []
for p in ps:
    sk, _ = tc.episode(n, tc.SHAPES[p['shape']], p['size'], p['rot'], p['seg'], p['along'], p['side'], rng.uniform(0.004, 0.025), rng=rng); S.append(sk.astype(np.float32))
school = T.school(n, GSEED)
with torch.no_grad(): Q = np.concatenate([hd(T.cell_states(school, torch.from_numpy(np.stack(S[i:i + 100])))).numpy() for i in range(0, len(S), 100)])


def run(i, on, rec):
    return F.episode(ps[i], TF.RingCell(net, T.Schedule(n, Q[i], on=on)), record=rec)


cases, held = [], {'now': [], 'late': []}
for i, p in enumerate(ps):
    r = run(i, 0, i < 6); held['now'].append(bool(r['held'])); held['late'].append(bool(run(i, ON, False)['held']))
    if i < 6:
        cases.append(dict(p=dict(shape=int(p['shape']), size=float(p['size']), rot=float(p['rot']), seg=int(p['seg']), along=float(p['along']), side=int(p['side'])),
                          skin=S[i].round(6).tolist(), field=Q[i].tolist(), P=[t[0].round(6).tolist() for t in r['trace']], obj=[t[1].round(6).tolist() for t in r['trace']],
                          held=bool(r['held']), drop_end=r['drop_end']))
json.dump(dict(on=ON, cases=cases, held=held), open(f'{OUT}/field_ref16.json', 'w'))
print('held over %d touches: at once %.3f, 0.4 s late %.3f' % (NTEST, np.mean(held['now']), np.mean(held['late'])))
