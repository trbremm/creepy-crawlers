"""Heritable extension of the whole T1 genome. Two mirrored field memories."""
import json
from pathlib import Path
from . import whole

ROOT=Path(__file__).resolve().parents[1]


def write():
    return dict(format='t1-ring-pair-v1',founder=whole.write(),part='bit_ring_b4_s2',
                axes=['vx','vy'],slices=6,write_scale=.05,read_scale=1.)


def grow(gene):
    if gene!=write():raise ValueError('unsupported T1 ring genome')
    board=whole.grow(gene['founder'])
    text=(ROOT/'docs/memory/parts.js').read_text().strip()
    shelf=json.loads(text.removeprefix('window.MEMPARTS = ').removesuffix(';'))
    ports=board['body']['ports']
    used={k for port in ports.values() for k in port['sites']}
    free=sorted(set(range(len(board['bonds'])))-used)
    n=gene['slices']
    ports['ring_memory']=dict(sites=free[:1+2*n],scale=[gene['read_scale']]*(2*n))
    if len(ports['ring_memory']['sites'])!=1+2*n:raise ValueError('missing terminals')
    board['memory']=dict(gene=gene,consts=shelf['consts'],part=shelf['parts'][gene['part']])
    if whole.say_back(board)!=gene['founder']:raise ValueError('founder changed')
    return board

