"""The shelf of the part library (LOG 2026-12-08 10:34). Each part is library/parts/<name>.pt (the part dict: r, th, z, B, G, A, base) and
library/parts/<name>.json (metadata: kind, job, seed, port layout, school and settings, scores, ready).
  python library/lib.py                -> list the shelf
  python library/lib.py import-field   -> copy the field-port wave parts (ribbon/runs/field_dip_*) onto the shelf, unchanged"""
import os, sys, json, glob, torch
HERE = os.path.dirname(os.path.abspath(__file__)); SHELF = os.path.join(HERE, 'parts'); os.makedirs(SHELF, exist_ok=True)
if HERE not in sys.path: sys.path.insert(0, HERE)
import port as PT

CHAIN_PORT = dict(layout='chain: [field] [part] x n', reads='arrow x of the slice before (a field slice at a join)', writes='own arrow x (dip code)', lag=1)


def save(name, part, meta):
    torch.save({k: v.detach().clone() for k, v in part.items()}, f'{SHELF}/{name}.pt')
    meta = dict(name=name, **meta); json.dump(meta, open(f'{SHELF}/{name}.json', 'w'), indent=1); return meta


def load(name):
    """<name>@1x: a field part (library/fieldpart.py) baked once at 1x (fieldpart.bake, rotation 0, no jitter) as an ordinary part dict,
    which is what the browser toys run (log 2026-12-09 integration, 2026-12-12 density director)"""
    if name.endswith('@1x'):
        import fieldpart as FP; return FP.bake(FP.load(name[:-3]))
    return torch.load(f'{SHELF}/{name}.pt')


def meta(name): return json.load(open(f'{SHELF}/{name[:-3] if name.endswith("@1x") else name}.json'))


def shelf(kind=None, job=None, ready=True):
    out = []
    for fn in sorted(glob.glob(f'{SHELF}/*.json')):
        m = json.load(open(fn))
        if (kind is None or m['kind'] == kind) and (job is None or m['job'] == job) and (not ready or (m.get('ready') and not m.get('superseded') and not m.get('held'))): out.append(m['name'])
    return out


def import_field():
    os.environ['CODE'] = 'dip'; sys.path.insert(0, PT.RIB); import fieldport as F
    for job in ('body', 'invert'):
        for s in (1, 2, 3):
            src = f'field_dip_{job}_s{s}'; p = F.load(src, s); r = json.load(open(f'{PT.RIB}/results/{src}.json'))
            part = dict(r=p['r'], th=p['th'], z=p['z'], B=p['B'], G=p['G'], A=p['A'], base=p['gin'][:, 1] + p['bias'])
            sc = r['test']; ready = sc['alone_12']['followed'] == 1.0
            save(f'wave_{job}_s{s}', part, dict(kind='chain', job=job, seed=s, port=CHAIN_PORT,
                 school=dict(script='ribbon/fieldport.py', env=dict(CODE='dip', JOB=job, SEED=s), steps=r['steps'], slices=r['nseg'],
                             signal='sine, period 12-24 ticks, 0-3 field slices at random joins', log='LOG 2026-12-08 10:05, 10:19'),
                 scores={k: dict(followed=v['followed'], amp_tail=round(v['amp_tail'], 3), phase_tail=round(v['phase_tail'], 1)) for k, v in sc.items()},
                 ready=ready, bar='all 12 training slices followed (RMSE < 0.25)'))
            print(f'wave_{job}_s{s}: ready {ready}')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'import-field': import_field()
    else:
        for fn in sorted(glob.glob(f'{SHELF}/*.json')):
            m = json.load(open(fn)); print(f"{m['name']:22s} {m['kind']:6s} {m['job']:8s} seed {m['seed']}  {'ready' if m.get('ready') else 'NOT READY'}{'  (superseded by ' + m['superseded'] + ')' if m.get('superseded') else ''}{'  (held off the shelf: ' + m['held'] + ')' if m.get('held') else ''}")
