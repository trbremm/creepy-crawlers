"""Export the memory toy's parts (docs/memory/parts.json) and reference runs to check the JS against (docs/memory/check.js).
  BIT=bit_ring_b2_s2 python memory/export_js.py
Reference runs: the relay ring (n 8, memory and clock) and the bit ring (n 6) on a fixed write sequence, arrow x of every slice per tick."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); sys.path.insert(0, LIB); sys.path.insert(0, HERE)
import port as PT, lib
import latch as L
torch.set_num_threads(1)
OUT = os.path.join(HERE, '..', 'docs', 'memory')
RELAYS = ['relay_avg_s3', 'relay_dens_norm_s2', 'relay_avg_s2']
BITS = os.environ.get('BIT', 'bit_ring_b2_s2').split(',')


def part(p): return {k: (v.reshape(-1).tolist() if k != 'A' else float(v.reshape(()))) for k, v in p.items()}


def writes(T):
    c = np.zeros(T, np.float32)
    for t0, d, v in ((5, 3, 0.9), (60, 2, -0.6), (140, 1, 0.5), (200, 4, -1.0), (300, 1, 0.1), (330, 6, 0.4)): c[t0:t0 + d] = v
    return c


@torch.no_grad()
def main():
    os.makedirs(OUT, exist_ok=True); names = RELAYS + BITS
    consts = dict(K=PT.K, REACH=PT.REACH, ALPHA=PT.ALPHA, CENTRES=[float(v) for v in PT.CENTRES], BW=PT.BW, FIELD_R=0.6, FIELD_Z=0.5)
    meta = {n: {k: lib.meta(n).get(k) for k in ('job', 'seed', 'scores', 'ready', 'bar')} for n in names}
    json.dump(dict(consts=consts, parts={n: part(lib.load(n)) for n in names}, meta=meta, relays=RELAYS, bits=BITS,
                   source='memory/export_js.py from library/parts (relays: library/school.py, library/density_school.py; bit: memory/bitschool.py)'),
              open(f'{OUT}/parts.json', 'w'), separators=(',', ':'))
    open(f'{OUT}/parts.js', 'w').write('window.MEMPARTS = ' + open(f'{OUT}/parts.json').read() + ';\n')
    ref = dict(relay={}, bit={})
    for seam in (False, True):                             # relay ring n 8: write +0.9 for 14 ticks, then free
        R = L.Ring(lib.load('relay_avg_s3'), 8); rec = []
        for t in range(240):
            j = torch.tensor([0.9]) if t < 14 else PT.turn(torch.stack([R.last(), torch.zeros(1)], 1), 'half' if seam else None)[:, 0]
            rec.append([float(v) for v in R.step(j)[0]])
        ref['relay']['clock' if seam else 'bit'] = dict(part='relay_avg_s3', n=8, write=0.9, write_ticks=14, x=rec)
    import bitschool as BS
    BS.SHAPE_OF['ring'] = True; c = writes(420); n = 6
    st = PT.Strip(BS.slots_for(lib.load(BITS[0]), n), loop=True); o = BS.run(st, torch.tensor(c)[None], n)[0]
    ref['bit'] = dict(part=BITS[0], n=n, c=c.tolist(), x=o.tolist())
    json.dump(ref, open(f'{OUT}/ref.json', 'w')); print('wrote', OUT, os.path.getsize(f'{OUT}/parts.json'), 'bytes')


if __name__ == '__main__':
    main()
