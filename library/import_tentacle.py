"""Put the tentacle's field-port parts on the shelf (tentacle thread, walk/tentfield.py, PR 31; LOG 2026-12-08 entries of that thread).
They are not volume slices: the touch head is a small network driving a ring of 16 points with learned angles (frozen touch school
underneath), and the bend cell is a two-layer network that reads its segment's clean 16-value port ring. So they sit on the shelf as kind
'module' with walk/tentfield.py as their runtime; the port between them is the field port (dip code: arrow = (side x spot, 0) per segment).
  python library/import_tentacle.py"""
import os, sys, json, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib
W = os.path.join(HERE, '..', 'walk')
heads = json.load(open(f'{W}/results/feel/tfield_heads.json')); boards = json.load(open(f'{W}/results/feel/tfield_boards.json'))
for s in (1, 2, 3):
    for job, src, runtime in (('touch', f'tfield_head_{s}', 'walk/tentfield.py:RingHead'), ('touch_n16', f'tfield_head_n16_{s}', 'walk/tentfield.py:RingHead'), ('bend', f'tfield_bend_{s}', 'walk/tentfield.py:RingCell')):
        sd = torch.load(f'{W}/runs/{src}.pt', map_location='cpu'); key = src.replace('tfield_', '')
        sc = heads.get(key) if job != 'bend' else {k: v for k, v in boards.items() if k.endswith(f'_b{s}')}
        lib.save(f'tentacle_{job}_s{s}', dict(sd), dict(kind='module', job=f'tentacle {job}', seed=s, version='from the tentacle thread', runtime=runtime,
                 volume='not a volume slice: ' + ('a small network driving a ring of 16 points with learned angles' if job != 'bend' else 'a two-layer network reading the clean port ring'),
                 port=dict(code='field ring of 16 points per segment, dip: arrow = (side x spot, 0)', role='sender' if job != 'bend' else 'receiver'),
                 school=dict(script='walk/tentfield.py', source=f'walk/runs/{src}.pt'), scores=sc, ready=True, bar='as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)'))
        print(f'tentacle_{job}_s{s} <- {src}')
