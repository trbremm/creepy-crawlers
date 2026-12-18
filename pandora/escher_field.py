"""Bird adapter for the Oppenheimer #301 and #302 reciprocal picture field."""
import json
from pathlib import Path
import re
import struct
import subprocess
import zlib


ROOT = Path(__file__).resolve().parents[1]
SIZE = 80
WINGS = ("ring","star","spotted","striped")
EYES = ("ring","star","dot")
CHESTS = ("teal","red","blue")

def name(ports):
    return "".join(map(str,ports))+".png"

FILES = ["pandora/shared_picture.mjs","volumes/shared_picture.mjs","volumes/voice.mjs"]
def session(gene, op, items, saved=None, mode="live", split=False, exchange=False):
    from mendel import shared_picture as dna
    from .escher_school import node_env
    board = dna.grow(gene)
    files = FILES + (["volumes/development.mjs"] if "development" in gene else [])
    cmd = ["node","--permission",*["--allow-fs-read="+f for f in files],FILES[0]]
    packet = dict(board=board, op=op, items=items, saved=saved, mode=mode,
                  split=split, exchange=exchange)
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, env=node_env(),
                      input=json.dumps(packet, allow_nan=False).encode(), timeout=180))


def png(rgb):
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    width = 3*SIZE
    pixels = b"".join(b"\0"+bytes(rgb[i:i+width]) for i in range(0,len(rgb),width))
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",SIZE,SIZE,8,2,0,0,0))
            +chunk(b"IDAT",zlib.compress(pixels,9))+chunk(b"IEND",b""))


def read_png(path):
    # Only the school's own RGB, unfiltered, single-chunk encoding.
    raw = path.read_bytes()
    if len(raw)>30000 or raw[37:41]!=b"IDAT":
        raise ValueError("Expected an 80x80 school PNG")
    size = SIZE*(3*SIZE+1)
    data = zlib.decompressobj().decompress(raw[41:-16], size+1)
    rgb = [v for i,v in enumerate(data) if i%(3*SIZE+1)]
    if (len(data)!=size or len(rgb)!=SIZE*SIZE*3 or
            any(data[i] for i in range(0,len(data),3*SIZE+1)) or
            raw[:33]!=png(rgb)[:33] or raw[-12:]!=png(rgb)[-12:] or
            int.from_bytes(raw[33:37],"big")!=len(raw)-57 or
            zlib.crc32(raw[37:-16])!=int.from_bytes(raw[-16:-12],"big")):
        raise ValueError("Expected the school PNG encoding")
    return rgb



FIELD = ROOT/'escher/bird/field/run'


def caption(ports):
    if None in ports:
        return "Unresolved."
    i,j,k = ports
    return f"A bird with {EYES[j]} eyes, {WINGS[i]} wing markings and a {CHESTS[k]} chest."


def ports_from_plan(plan):
    """External port wiring for the three attributes in the studio teacher."""
    body = re.search(r'\b(teal|red|blue) oval middle with five gold (rings|stars|spots|stripes) both\.',plan)
    eyes = re.search(r'\bone large white (ring|star|dot) both\.',plan)
    if not body or not eyes:
        raise ValueError('No supported bird plan from the clause reader')
    return [('rings','stars','spots','stripes').index(body[2]),EYES.index(eyes[1]),CHESTS.index(body[1])]


def compose(prompts, seed=11, folder=FIELD):
    from .escher_clauses import interpret, words
    reader = json.loads((ROOT/f'escher/bird/clauses/{seed}.json').read_bytes())
    plans,runs = interpret(reader,prompts)
    if any(not r['ok'] or 'bird' not in words(t) for r,t in zip(runs,prompts,strict=True)):
        raise ValueError('Expected nested bird descriptions')
    ports = [ports_from_plan(p) for p in plans]
    pupil = json.loads((folder/f'{seed}.json').read_bytes())
    images = session(pupil['gene'],'draw',ports,pupil['saved'])
    return images,[dict(request=t,links=r['links'],plan=p,ports=q)
                   for t,r,p,q in zip(prompts,runs,plans,ports,strict=True)]


def describe(paths,seed=11,folder=FIELD):
    pupil = json.loads((folder/f'{seed}.json').read_bytes())
    return session(pupil['gene'],'describe',[read_png(p) for p in paths],pupil['saved'])


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--draw')
    action.add_argument('--describe',type=Path)
    parser.add_argument('--out',type=Path)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--folder',type=Path,default=FIELD)
    source.add_argument('--folded',action='store_true',help='Use separated picture contacts')
    parser.add_argument('--seed',type=int,choices=[11,29,47],default=11)
    args = parser.parse_args()
    if args.folded:
        args.folder = FIELD.parent/'fold'
    if args.draw:
        if not args.out:
            parser.error('Supply --out for a drawing')
        images,trace = compose([args.draw],args.seed,args.folder)
        with args.out.open('xb') as f:
            f.write(png(images[0]))
        print(json.dumps(trace[0]))
    else:
        print(caption(describe([args.describe],args.seed,args.folder)[0]['ports']))
