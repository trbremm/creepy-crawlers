"""Plot raw ink masks at native resolution. No resampling."""
import json
from pathlib import Path
import struct
import zlib
import numpy as np
from .ink_duet import unpack,ROOT


def png(path,mask):
    def chunk(k,s):
        return struct.pack(">I",len(s))+k+s+struct.pack(">I",zlib.crc32(k+s))
    ihdr=struct.pack(">IIBBBBB",mask.shape[1],mask.shape[0],8,2,0,0,0)
    pixels=b"".join(b"\0"+np.where(row[:,None],[60,37,22],[238,212,162]).astype("uint8").tobytes() for row in mask)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",ihdr)+chunk(b"IDAT",zlib.compress(pixels))+chunk(b"IEND",b""))


def gallery(folder):
    trials=json.loads((folder/"plates.json").read_bytes())
    def panel(key,t):
        d=trials[key]
        return unpack(d["snap"][t]["ink"],d["w"],d["h"])
    png(folder/"progress.png",np.hstack([panel("both",t) for t in range(4)]))
    keys=("neither","DtoE","EtoD","both") if "neither" in trials else ("free","wrong","both4","both")
    png(folder/"cut.png",np.hstack([panel(key,-1) for key in keys]))


if __name__=="__main__":
    for d in ("pilot","reach","fork","even","guard","triad","tiles","relation","future"):
        gallery(ROOT/"escher/ink"/d)
