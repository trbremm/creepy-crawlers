import sys, json
sys.path.insert(0, '/tmp/tf/run')
from ref import *
n = 16; C.set_n(n); seed = 3; ps = C.touches(n, 300, 77_700 + n)
bend = Bend(f'/tmp/tf/w/bend_{seed}_8to16.pt'); touch = Touch(f'/tmp/tf/w/touch16_{seed}.pt'); rng = np.random.default_rng(seed + 900); cases = []; allp = []; heldg = []; heldt = []
for i, p in enumerate(ps):
    depth = rng.uniform(0.004, 0.025); sk, lab = tc.episode(n, tc.SHAPES[p['shape']], p['size'], p['rot'], p['seg'], p['along'], p['side'], depth, rng=rng); sk = sk.astype(np.float32)
    g, (w, att, what, img) = guess(touch, sk); rg = F.episode(p, bend.cell(g), record=(i < 6)); rt = F.episode(p, bend.cell(p)); heldg.append(bool(rg['held'])); heldt.append(bool(rt['held']))
    allp.append(dict(shape=int(p['shape']), size=float(p['size']), rot=float(p['rot']), seg=int(p['seg']), along=float(p['along']), side=int(p['side']), depth=float(depth), gseg=int(g['seg']), gside=int(g['side'])))
    if i < 6:
        W = rg['world']
        cases.append(dict(p=allp[-1], obj0=W.obj0.tolist(), skin=sk.round(5).tolist(), w=w.tolist(), what=what.tolist(), img=img.round(4).tolist(), guess=dict(seg=g['seg'], side=g['side']),
                          P=[t[0].round(6).tolist() for t in rg['trace']], obj=[t[1].round(6).tolist() for t in rg['trace']], held=bool(rg['held']), drop_end=rg['drop_end']))
os.environ['MUSCTH'] = '2.4'
xml = tt.xml(n, muscles=True, floor=True)
def flat(d): return {k.replace('.', '_'): [float('%.6g' % x) for x in np.asarray(v).ravel()] for k, v in d.items()}
json.dump(dict(xml=xml, radii=tt.radii(n).tolist(), cases=cases, touches=allp, held_guess=heldg, held_true=heldt), open('/tmp/tf/run/ref16.json', 'w'))
json.dump(dict(bend=flat(bend.p), touch=flat(touch.p)), open('/tmp/tf/run/feel_weights.json', 'w'), separators=(',', ':'))
print('held guess %.3f true %.3f' % (np.mean(heldg), np.mean(heldt)), 'MUSCTH', tt.MUSCTH, len(xml), {k: np.asarray(v).shape for k, v in touch.p.items()})
