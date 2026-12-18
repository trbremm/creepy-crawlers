"""Reusable square plate adapted from escher_tree at 2eda0098.
The palette, position codes and PNG writer follow the tree school.
"""
import math

from mendel import escher
from .escher_vision import session

W = H = 64
GRID = [(x,y) for y in range(H) for x in range(W)]


def distance(p,q):
    return sum((x-y)**2 for x,y in zip(p,q))


def pigments(train):
    # Shared 13-well paint box. No hand-picked hues, roles or held-out samples.
    colours=[train[0]]
    nearest=[float("inf")]*len(train)
    while len(colours)<13:
        nearest=[min(d,distance(p,colours[-1])) for d,p in zip(nearest,train)]
        colours.append(train[nearest.index(max(nearest))])
    for _ in range(10):
        groups=[[] for c in colours]
        for p in train:
            groups[closest(p,colours)].append(p)
        colours=[tuple(round(sum(channel)/len(g)) for channel in zip(*g)) if g else c
                 for c,g in zip(colours,groups)]
    return colours


def closest(p,colours):
    return min(range(len(colours)),key=lambda i:distance(p,colours[i]))


def blank(width=W,height=H):
    # Same position sensors for every subject. No frame or pigment arguments.
    return [[round(.5+.5*math.cos(math.pi*u*(x+.5)/width)*math.cos(math.pi*v*(y+.5)/height),6)
             for u in range(5) for v in range(5)] for y in range(height) for x in range(width)]


def print_actions(path,actions,colours):
    # Lossless nearest enlargement. Only motor IDs and their ink wells enter.
    import struct,zlib
    def chunk(key,b):
        return struct.pack(">I",len(b))+key+b+struct.pack(">I",zlib.crc32(key+b))
    scale=10
    pixels=b"".join((b"\0"+b"".join(bytes(colours[a])*scale for a in actions[i:i+W]))*scale
                    for i in range(0,len(actions),W))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W*scale,H*scale,8,2,0,0,0))
                     +chunk(b"IDAT",zlib.compress(pixels,9))+chunk(b"IEND",b""))


TILES = [[(y+j)*W+x+i for j in range(8) for i in range(8)]
         for y in range(0,H,8) for x in range(0,W,8)]


def assemble(rows):
    actions=[None]*len(GRID)
    for indices,row in zip(TILES,rows,strict=True):
        for i,a in zip(indices,row,strict=True):
            actions[i]=a
    return actions


def sensors(code):
    if code not in ("tiles","tiles-fresh","spot","spot-fresh","spot-half"):
        raise ValueError("Unknown position sensor")
    if code.startswith("tiles"):
        return blank(8,8)
    falloff=2 if code=="spot-half" else .5
    return [[round(math.exp(-falloff*((x*4/7-u)**2+(y*4/7-v)**2)),6)
             for v in range(5) for u in range(5)] for y in range(8) for x in range(8)]


def replay_tiles(saved):
    inputs=sensors(saved["code"])
    board=escher.grow(saved["gene"])
    outputs=session(board,[dict(saved=s,probes=inputs) for s in saved["states"]])
    if [o["state"] for o in outputs] != saved["states"]:
        raise ValueError("Frozen weights changed")
    return assemble([o["tests"] for o in outputs])
